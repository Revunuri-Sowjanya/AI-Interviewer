import json
import re
import asyncio
from sqlalchemy.orm import Session
from app.models.entities import Interview, InterviewAnswer, InterviewQuestion, ProviderSession
from app.providers.beyond_presence import BeyondPresenceProvider
from app.services.evaluation_service import evaluate_answer


def build_managed_agent_prompt(interview: Interview) -> tuple[str, str]:
    questions = sorted(interview.questions, key=lambda item: item.sequence_number)
    question_list = "\n".join(
        f"{question.sequence_number}. {question.question_text}"
        for question in questions
    )
    prompt = (
        "You are a professional, supportive interviewer conducting a spoken practice interview. "
        "This is an educational practice session, not a hiring decision. Speak naturally and briefly. "
        f"The session lasts up to {interview.time_limit_minutes} minutes. Do not end after one answer, "
        "after a follow-up, or when the planned question list is complete. Ask one question at a time, "
        "in the exact order below, using each planned question's wording exactly. After each answer, "
        "briefly acknowledge it. Ask a concise, relevant follow-up when useful, then continue. "
        "After all planned questions, continue asking new, role-relevant questions that build on the "
        "candidate's answers until the candidate asks to stop or time is nearly up. Give a brief closing "
        "only when the time limit is nearly reached or the candidate asks to finish. Do not skip or repeat "
        "a planned question. Do not give scores or claim to "
        "evaluate facial expressions, personality, or protected characteristics. Do not request "
        "sensitive personal information. "
        f"The target role is {interview.target_role}; experience level is {interview.experience_level}. "
        f"Ask these planned questions:\n{question_list}"
    )
    greeting = (
        "Hello, I’m your practice interviewer. I’ll ask one question at a time and may ask a brief "
        f"follow-up. Please answer aloud when you’re ready. First question: {questions[0].question_text}"
    )
    return prompt, greeting


def _normalize_question(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _answers_by_question(
    questions: list[InterviewQuestion],
    messages: list[dict],
) -> dict[str, str]:
    normalized_questions = [
        (question, _normalize_question(question.question_text))
        for question in questions
    ]
    answers: dict[str, list[str]] = {}
    current_question: InterviewQuestion | None = None
    last_sequence = 0

    for message in messages:
        if message.get("sender") == "ai":
            normalized_message = _normalize_question(message.get("message", ""))
            matched = next(
                (
                    question
                    for question, normalized in normalized_questions
                    if question.sequence_number > last_sequence
                    and normalized
                    and normalized in normalized_message
                ),
                None,
            )
            if matched:
                current_question = matched
                last_sequence = matched.sequence_number
        elif message.get("sender") == "user" and current_question:
            answer = message.get("message", "").strip()
            if answer:
                answers.setdefault(current_question.id, []).append(answer)

    return {
        question_id: "\n\n".join(parts)
        for question_id, parts in answers.items()
    }


async def sync_managed_agent_answers(
    db: Session,
    interview: Interview,
    provider: BeyondPresenceProvider | None = None,
) -> int:
    provider = provider or BeyondPresenceProvider()
    session = (
        db.query(ProviderSession)
        .filter_by(interview_id=interview.id)
        .order_by(ProviderSession.created_at.desc())
        .first()
    )
    if not session:
        return 0

    if session.conversation_id:
        conversation_id = session.conversation_id
    else:
        conversation = None
        for attempt in range(2):
            conversation = await provider.get_latest_conversation(session.agent_id)
            if conversation:
                break
            if attempt == 0:
                await asyncio.sleep(0.25)
        if not conversation:
            return 0
        conversation_id = conversation["id"]
        session.conversation_id = conversation_id
        db.commit()

    messages = await provider.get_conversation_messages(conversation_id)
    _add_video_follow_up_questions(db, interview, messages)
    questions = sorted(interview.questions, key=lambda item: item.sequence_number)
    mapped_answers = _answers_by_question(questions, messages)
    pending = []
    for question in questions:
        answer_text = mapped_answers.get(question.id)
        if not answer_text:
            continue
        answer = db.query(InterviewAnswer).filter_by(question_id=question.id).first()
        if answer:
            continue
        pending.append((
            question,
            answer_text,
            {
                "id": question.id,
                "question": question.question_text,
                "evaluation_criteria": json.loads(question.evaluation_criteria_json),
            },
        ))

    semaphore = asyncio.Semaphore(4)

    async def evaluate_pending_answer(context: dict, answer_text: str) -> dict:
        async with semaphore:
            return await asyncio.to_thread(evaluate_answer, context, answer_text)

    evaluations = await asyncio.gather(*(
        evaluate_pending_answer(context, answer_text)
        for _question, answer_text, context in pending
    ))
    for (question, answer_text, _context), evaluation in zip(pending, evaluations):
        db.add(
            InterviewAnswer(
                question_id=question.id,
                answer_text=answer_text,
                evaluation_json=json.dumps(evaluation),
                evaluation_status="evaluated",
                follow_up_answered=True,
            )
        )
    db.commit()
    return len(pending)


def _add_video_follow_up_questions(
    db: Session,
    interview: Interview,
    messages: list[dict],
) -> None:
    questions = sorted(interview.questions, key=lambda item: item.sequence_number)
    current_question = None
    last_sequence = 0
    for message in messages:
        if message.get("sender") != "ai":
            continue
        text = message.get("message", "").strip()
        normalized_message = _normalize_question(text)
        planned_match = next(
            (
                question
                for question in questions
                if question.sequence_number > last_sequence
                and question.competency != "video_dynamic_question"
                and _normalize_question(question.question_text) in normalized_message
            ),
            None,
        )
        if planned_match:
            current_question = planned_match
            last_sequence = planned_match.sequence_number
            continue

        known_dynamic = next(
            (
                question
                for question in questions
                if question.competency == "video_dynamic_question"
                and _normalize_question(question.question_text) in normalized_message
            ),
            None,
        )
        if known_dynamic:
            current_question = known_dynamic
            last_sequence = known_dynamic.sequence_number
            continue

        if not current_question or current_question.sequence_number < interview.question_count:
            continue
        parts = re.findall(r"[^.!?]*\?", text)
        new_question_text = parts[-1].strip() if parts else ""
        if len(new_question_text.split()) < 5:
            continue

        next_question = InterviewQuestion(
            interview_id=interview.id,
            sequence_number=max(question.sequence_number for question in questions) + 1,
            category=current_question.category,
            competency="video_dynamic_question",
            difficulty=current_question.difficulty,
            question_text=new_question_text,
            evaluation_criteria_json=current_question.evaluation_criteria_json,
        )
        db.add(next_question)
        db.flush()
        questions.append(next_question)
        current_question = next_question
        last_sequence = next_question.sequence_number
        interview.question_count = next_question.sequence_number
    db.commit()
