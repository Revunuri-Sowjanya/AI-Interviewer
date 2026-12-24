import asyncio
import json
from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.entities import Candidate, Interview, InterviewAnswer, InterviewQuestion
from app.schemas.common import AnswerCreate
from app.services.evaluation_service import evaluate_answer
from app.services.follow_up_service import decide_follow_up
from app.services.interview_timing import remaining_seconds
from app.api.v1.candidates import require_candidate

router = APIRouter(prefix="/interviews", tags=["answers"])


def evaluate_persisted_answer(db: Session, answer: InterviewAnswer, question: InterviewQuestion) -> dict:
    return evaluate_answer({
        "id": question.id,
        "question": question.question_text,
        "evaluation_criteria": json.loads(question.evaluation_criteria_json),
    }, answer.answer_text)


@router.post("/{interview_id}/answers")
async def submit_answer(interview_id: str, payload: AnswerCreate, db: Session = Depends(get_db),
                        session_token: str | None = Header(default=None, alias="X-Session-Token")):
    interview = db.get(Interview, interview_id)
    if not interview:
        raise HTTPException(404, "Interview not found")
    require_candidate(db.get(Candidate, interview.candidate_id), session_token)
    if interview.status == "paused":
        raise HTTPException(409, "Interview is paused")
    if interview.status in ("completed", "incomplete", "failed"):
        raise HTTPException(409, "This interview has ended")
    if remaining_seconds(interview) <= 0:
        raise HTTPException(409, "The interview time limit has been reached")
    from app.services.interview_engine import active_question
    active = active_question(db, interview_id)
    if not active:
        raise HTTPException(409, "There are no unanswered questions")
    existing = db.query(InterviewAnswer).filter_by(question_id=active.id).first()
    if existing and not (existing.follow_up_text and not existing.follow_up_answered):
        raise HTTPException(409, "This answer has already been submitted")
    if existing and existing.follow_up_text and not existing.follow_up_answered:
        existing.answer_text = (
            existing.answer_text.rstrip()
            + "\n\nFollow-up response: "
            + payload.answer_text
        )
        existing.follow_up_answered = True
        existing.submitted_at = __import__("datetime").datetime.utcnow()
        existing.evaluation_status = "pending"
        db.commit()

    answer_text = existing.answer_text if existing else payload.answer_text
    evaluation_context = {
        "id": active.id,
        "question": active.question_text,
        "evaluation_criteria": json.loads(active.evaluation_criteria_json),
    }
    should_check_follow_up = not (
        existing and existing.follow_up_answered and existing.follow_up_text
    )
    tasks = [
        asyncio.to_thread(evaluate_answer, evaluation_context, answer_text),
    ]
    if should_check_follow_up:
        tasks.append(asyncio.to_thread(decide_follow_up, {
            "question": active.question_text,
            "competency": active.competency,
            "evaluation_criteria": evaluation_context["evaluation_criteria"],
        }, answer_text))
    results = await asyncio.gather(*tasks, return_exceptions=True)

    evaluation_result = results[0]
    if isinstance(evaluation_result, asyncio.CancelledError):
        raise evaluation_result
    if isinstance(evaluation_result, Exception):
        evaluation = None
        evaluation_status = "error"
    else:
        evaluation = evaluation_result
        evaluation_status = "evaluated"

    if existing:
        existing.evaluation_json = json.dumps(evaluation) if evaluation else None
        existing.evaluation_status = evaluation_status
        answer = existing
    else:
        answer = InterviewAnswer(question_id=active.id, answer_text=payload.answer_text.strip(),
                                 evaluation_json=json.dumps(evaluation) if evaluation else None,
                                 evaluation_status=evaluation_status,
                                 follow_up_answered=True)
        db.add(answer)
        db.flush()
    db.commit()
    follow_up = None
    if evaluation_status == "evaluated" and should_check_follow_up:
        follow_up_result = results[1]
        if isinstance(follow_up_result, asyncio.CancelledError):
            raise follow_up_result
        if not isinstance(follow_up_result, Exception):
            follow_up = follow_up_result
    if follow_up and interview.follow_up_count < 4:
        answer.follow_up_text = follow_up["question"]
        answer.follow_up_answered = False
        interview.follow_up_count += 1
        db.commit()
    else:
        answer.follow_up_text = None
        answer.follow_up_answered = True
        db.commit()
    from app.services.interview_engine import ensure_next_question
    ensure_next_question(db, interview)
    from app.api.v1.interviews import interview_status
    status = interview_status(db, interview_id)
    return {"submitted": True, "evaluation_status": evaluation_status,
            "evaluation": evaluation, "follow_up": follow_up if answer.follow_up_text and not answer.follow_up_answered else None,
            "interview": status}


@router.post("/{interview_id}/answers/retry-evaluation")
def retry_evaluation(interview_id: str, db: Session = Depends(get_db),
                     session_token: str | None = Header(default=None, alias="X-Session-Token")):
    interview = db.get(Interview, interview_id)
    if not interview:
        raise HTTPException(404, "Interview not found")
    require_candidate(db.get(Candidate, interview.candidate_id), session_token)
    questions = sorted(interview.questions, key=lambda item: item.sequence_number)
    failed = None
    for question in questions:
        answer = db.query(InterviewAnswer).filter_by(question_id=question.id).first()
        if answer and answer.evaluation_status == "error":
            failed = (answer, question)
            break
    if not failed:
        raise HTTPException(409, "There is no failed evaluation to retry")
    answer, question = failed
    try:
        evaluation = evaluate_persisted_answer(db, answer, question)
    except Exception as exc:
        raise HTTPException(503, "Evaluation is still unavailable. Your submitted answer is saved; retry later.") from exc
    answer.evaluation_json = json.dumps(evaluation)
    answer.evaluation_status = "evaluated"
    db.commit()
    from app.services.interview_engine import ensure_next_question
    ensure_next_question(db, interview)
    from app.api.v1.interviews import interview_status
    return {"evaluation": evaluation, "interview": interview_status(db, interview_id)}
