import json
import logging
from app.providers.groq_provider import GroqProvider
from app.prompts.templates import EVALUATION_PROMPT
from app.schemas.common import AnswerEvaluation

logger = logging.getLogger(__name__)

WEIGHTS = {
    "role_technical": 30,
    "communication": 20,
    "problem_solving": 20,
    "resume_project": 20,
    "behavioral": 10,
}


def _evaluation_response_schema() -> dict:
    schema = AnswerEvaluation.model_json_schema()
    schema.pop("title", None)
    schema["required"] = list(schema["properties"])
    schema["additionalProperties"] = False
    for field_schema in schema["properties"].values():
        field_schema.pop("title", None)
        field_schema.pop("default", None)
    return schema


def evaluate_answer(question: dict, answer: str) -> dict:
    try:
        provider = GroqProvider()
        if provider.client:
            validated = provider.complete_validated(
                EVALUATION_PROMPT,
                json.dumps({"question_id": question["id"], "question": question["question"],
                            "evaluation_criteria": question["evaluation_criteria"], "answer": answer}),
                AnswerEvaluation.model_validate,
                response_schema=_evaluation_response_schema(),
            )
            evaluation = validated.model_dump()
            evaluation["evaluation_source"] = "groq"
            return evaluation
    except Exception:
        logger.exception("Groq answer evaluation failed; using local evaluation fallback")

    return _evaluate_answer_locally(question, answer)


def _evaluate_answer_locally(question: dict, answer: str) -> dict:
    words = len(answer.split())
    score = 1 if words < 8 else 3 if words < 35 else 4
    if any(word in answer.lower() for word in ("because", "step", "result", "contribute", "learned")):
        score = min(5, score + 1)
    return {
        "question_id": question["id"],
        "score": score,
        "max_score": 5,
        "communication_score": score,
        "evidence": answer[:240],
        "strengths": ["Provided a direct response"] if score >= 3 else [],
        "improvements": ["Add a specific example and explain your reasoning"] if score < 5 else ["Consider quantifying the outcome"],
        "not_assessed": False,
        "evaluation_source": "local_fallback",
    }


def calculate_weighted_score(category_scores: dict[str, float]) -> int:
    total = 0.0
    for category, weight in WEIGHTS.items():
        value = category_scores.get(category)
        if value is not None:
            total += (value / 5.0) * weight
    return round(total)
