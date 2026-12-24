import json
import logging
import re
from app.providers.groq_provider import GroqProvider
from app.prompts.templates import NEXT_QUESTION_PROMPT, PLAN_PROMPT
from app.schemas.common import InterviewPlan, InterviewPlanQuestion, ResumeProfile

logger = logging.getLogger(__name__)


def _fallback_questions(role: str, profile: ResumeProfile | None) -> list[dict]:
    first = profile.projects[0] if profile and profile.projects else None
    skill = profile.skills[0] if profile and profile.skills else "your core field"
    return [
        {"id": "q1", "category": "resume_project", "competency": "project_understanding", "difficulty": "easy",
         "question": f"Your resume mentions {first}. What problem did this project solve and what was your contribution?" if first else f"Tell me about a project or learning experience relevant to {role}.",
         "evaluation_criteria": ["Explains the problem", "Identifies contribution", "Describes the approach"]},
        {"id": "q2", "category": "role_technical", "competency": "role_knowledge", "difficulty": "medium",
         "question": f"What is a core concept or tool in {skill} that you would use in a {role} role?",
         "evaluation_criteria": ["Demonstrates conceptual accuracy", "Explains practical relevance"]},
        {"id": "q3", "category": "behavioral", "competency": "teamwork", "difficulty": "medium",
         "question": "Describe a time you faced a difficult task. What did you do and what did you learn?",
         "evaluation_criteria": ["Uses a specific example", "Explains ownership", "Reflects on learning"]},
        {"id": "q4", "category": "problem_solving", "competency": "reasoning", "difficulty": "medium",
         "question": f"How would you approach troubleshooting a new problem as a {role}?",
         "evaluation_criteria": ["States assumptions", "Provides steps", "Includes validation"]},
        {"id": "q5", "category": "role_technical", "competency": "job_readiness", "difficulty": "medium",
         "question": f"What technical or professional area would you improve first for this {role} position, and how?",
         "evaluation_criteria": ["Shows self-awareness", "Provides a realistic plan"]},
        {"id": "q6", "category": "resume_project", "competency": "project_decisions", "difficulty": "medium",
         "question": "What was the hardest decision in a project, and how did you evaluate alternatives?",
         "evaluation_criteria": ["Identifies a decision", "Explains tradeoffs"]},
        {"id": "q7", "category": "behavioral", "competency": "adaptability", "difficulty": "medium",
         "question": "Tell me about feedback you received and how you acted on it.",
         "evaluation_criteria": ["Specific feedback", "Response", "Outcome"]},
        {"id": "q8", "category": "candidate_topic", "competency": "motivation", "difficulty": "easy",
         "question": f"Why are you interested in a {role} role, and what do you hope to contribute?",
         "evaluation_criteria": ["Clear motivation", "Connects interests to role"]},
    ]


def make_plan(role: str, profile: ResumeProfile | None, level: str, count: int) -> list[dict]:
    provider = GroqProvider()
    context = f"Target role: {role}\nExperience level: {level}\nQuestion count: {count}\nResume: {profile.model_dump_json() if profile else 'Not provided'}"
    if provider.client:
        try:
            validated = provider.complete_validated(
                PLAN_PROMPT,
                context,
                InterviewPlan.model_validate,
            )
            questions = [item.model_dump() for item in validated.questions]
            if len(questions) >= 1:
                return questions[:count]
        except Exception:
            logger.exception("Could not generate the initial interview plan; using fallback questions")

    return _fallback_questions(role, profile)[:count]


def make_next_question(
    role: str,
    profile: ResumeProfile | None,
    level: str,
    previous_questions: list[dict],
) -> dict:
    provider = GroqProvider()
    existing_text = [item["question"] for item in previous_questions]
    context = json.dumps({
        "target_role": role,
        "experience_level": level,
        "resume_profile": profile.model_dump() if profile else {},
        "previous_question_and_answer_pairs": previous_questions[-6:],
    })
    if provider.client:
        try:
            question = provider.complete_validated(
                NEXT_QUESTION_PROMPT,
                context,
                InterviewPlanQuestion.model_validate,
            ).model_dump()
            if question["question"].strip() and not _is_duplicate(question["question"], existing_text):
                return question
        except Exception:
            logger.exception("Could not generate the next interview question; using a fallback")

    fallback = _fallback_questions(role, profile)
    for question in fallback:
        if not _is_duplicate(question["question"], existing_text):
            return question

    fallback_questions = [
        "How would you prioritize competing quality risks and decide what to address first?",
        "How would you investigate a defect that cannot be reproduced consistently?",
        "How would you communicate a release-blocking issue and verify it was resolved?",
        "What trade-offs would you consider when improving reliability in a system?",
        "How would you approach learning an unfamiliar tool needed for a project?",
        "How would you handle a disagreement about the best technical approach?",
        "What would you measure to tell whether a process improvement worked?",
        "How would you reduce risk when making a change to a critical feature?",
    ]
    for question_text in fallback_questions:
        if not _is_duplicate(question_text, existing_text):
            return {
                "id": f"q{len(existing_text) + 1}",
                "category": "problem_solving",
                "competency": "continued_practice",
                "difficulty": "medium",
                "question": question_text,
                "evaluation_criteria": ["Explains a relevant challenge", "Describes a practical approach", "Identifies a way to validate the result"],
            }

    return {
        "id": f"q{len(existing_text) + 1}",
        "category": "problem_solving",
        "competency": "continued_practice",
        "difficulty": "medium",
        "question": f"For a new scenario in a {role} role, how would you choose an approach and measure its success for scenario {len(existing_text) + 1}?",
        "evaluation_criteria": ["Explains a relevant challenge", "Describes a practical approach", "Identifies a way to validate the result"],
    }


def _is_duplicate(question: str, existing: list[str]) -> bool:
    normalize = lambda value: re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()
    normalized = normalize(question)
    return any(normalized == normalize(item) for item in existing)
