import json
from app.prompts.templates import FOLLOW_UP_PROMPT
from app.providers.groq_provider import GroqProvider
from app.schemas.common import FollowUpDecision


def decide_follow_up(question: dict, answer: str) -> dict | None:
    provider = GroqProvider()
    if provider.client:
        try:
            decision = provider.complete_validated(
                FOLLOW_UP_PROMPT,
                json.dumps({"question": question["question"], "answer": answer,
                            "objective": question["competency"], "criteria": question["evaluation_criteria"]}),
                FollowUpDecision.model_validate,
            )
            if decision.should_follow_up:
                follow_up = decision.question.strip()
                if follow_up:
                    return {"question": follow_up, "reason": decision.reason}
        except Exception:
            return None
    words = len(answer.split())
    if 8 <= words <= 12:
        return {"question": "Could you add one specific example or explain the result?", "reason": "Clarify the evidence and outcome."}
    return None
