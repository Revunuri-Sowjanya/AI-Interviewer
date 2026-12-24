import json
import logging
import httpx
from datetime import datetime
from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.entities import Candidate, Resume, Interview, InterviewQuestion, ProviderSession
from app.models.entities import InterviewAnswer
from app.schemas.common import ResumeProfile
from app.services.interview_planner import make_plan
from app.services.interview_engine import ensure_next_question
from app.services.interview_timing import remaining_seconds
from app.api.v1.candidates import require_candidate
from app.providers.beyond_presence import BeyondPresenceProvider
from app.services.video_interview_service import sync_managed_agent_answers

router = APIRouter(prefix="/interviews", tags=["interviews"])
logger = logging.getLogger("ai_interviewer.interviews")


class InterviewCreate(BaseModel):
    candidate_id: str
    resume_id: str | None = None
    target_role: str = Field(min_length=1, max_length=200)
    experience_level: str = "entry_level"
    mode: str = "text"
    question_count: int = Field(default=5, ge=5, le=8)
    time_limit_minutes: int = Field(default=15, ge=1, le=30)


@router.post("", status_code=201)
def create_interview(payload: InterviewCreate, db: Session = Depends(get_db),
                     session_token: str | None = Header(default=None, alias="X-Session-Token")):
    require_candidate(db.get(Candidate, payload.candidate_id), session_token)
    if payload.mode not in ("text", "video"):
        raise HTTPException(422, "Mode must be text or video")
    profile = None
    if payload.resume_id:
        resume = db.get(Resume, payload.resume_id)
        if not resume or resume.deleted_at or resume.candidate_id != payload.candidate_id:
            raise HTTPException(404, "Resume not found")
        if resume.parsed_profile_json:
            profile = ResumeProfile.model_validate_json(resume.parsed_profile_json)
    interview = Interview(candidate_id=payload.candidate_id, resume_id=payload.resume_id,
                          target_role=payload.target_role.strip(), experience_level=payload.experience_level,
                          mode=payload.mode, question_count=payload.question_count,
                          time_limit_minutes=payload.time_limit_minutes, status="in_progress")
    db.add(interview)
    db.commit()
    db.refresh(interview)
    planned_questions = make_plan(payload.target_role, profile, payload.experience_level, payload.question_count)
    for index, item in enumerate(planned_questions, 1):
        db.add(InterviewQuestion(interview_id=interview.id, sequence_number=index, category=item["category"],
                                 competency=item["competency"], difficulty=item["difficulty"],
                                 question_text=item["question"],
                                 evaluation_criteria_json=json.dumps(item["evaluation_criteria"])))
    interview.question_count = len(planned_questions)
    interview.started_at = datetime.utcnow()
    db.commit()
    db.refresh(interview)
    first = sorted(interview.questions, key=lambda q: q.sequence_number)[0]
    return interview_status(db, interview.id)


@router.get("/{interview_id}")
def get_interview(interview_id: str, db: Session = Depends(get_db),
                  session_token: str | None = Header(default=None, alias="X-Session-Token")):
    interview = db.get(Interview, interview_id)
    if not interview:
        raise HTTPException(404, "Interview not found")
    require_candidate(db.get(Candidate, interview.candidate_id), session_token)
    ensure_next_question(db, interview)
    return interview_status(db, interview_id)


def interview_status(db: Session, interview_id: str):
    interview = db.get(Interview, interview_id)
    if not interview:
        raise HTTPException(404, "Interview not found")
    from app.services.interview_engine import active_question
    remaining = remaining_seconds(interview)
    active = active_question(db, interview_id) if remaining > 0 else None
    questions = sorted(interview.questions, key=lambda q: q.sequence_number)
    answered = sum(
        1 for question in questions
        if (answer := db.query(InterviewAnswer).filter_by(question_id=question.id).first())
        and answer.evaluation_status == "evaluated"
        and answer.follow_up_answered
    )
    current = None
    if active:
        current = {"id": active.id, "sequence_number": active.sequence_number, "category": active.category,
                   "competency": active.competency, "difficulty": active.difficulty,
                   "question": active.question_text,
                   "evaluation_criteria": json.loads(active.evaluation_criteria_json)}
    follow_up_text = None
    if active:
        active_answer = db.query(InterviewAnswer).filter_by(question_id=active.id).first()
        if active_answer and active_answer.follow_up_text and not active_answer.follow_up_answered:
            follow_up_text = active_answer.follow_up_text
    return {"id": interview.id, "status": interview.status, "target_role": interview.target_role,
            "mode": interview.mode, "question_count": interview.question_count,
            "answered_count": answered, "current_question": current, "follow_up": follow_up_text,
            "paused_at": interview.paused_at.isoformat() if interview.paused_at else None,
            "time_limit_minutes": interview.time_limit_minutes, "remaining_seconds": remaining}


@router.post("/{interview_id}/next")
def next_question(interview_id: str, db: Session = Depends(get_db),
                  session_token: str | None = Header(default=None, alias="X-Session-Token")):
    interview = db.get(Interview, interview_id)
    if not interview:
        raise HTTPException(404, "Interview not found")
    require_candidate(db.get(Candidate, interview.candidate_id), session_token)
    ensure_next_question(db, interview)
    return interview_status(db, interview_id)


async def _finish_video_session(db: Session, interview: Interview) -> None:
    if interview.mode != "video":
        return
    provider = BeyondPresenceProvider()
    try:
        await sync_managed_agent_answers(db, interview, provider)
    except (httpx.HTTPStatusError, httpx.RequestError, RuntimeError, ValueError) as exc:
        db.rollback()
        logger.exception("Could not retrieve Beyond Presence interview transcript")
        raise HTTPException(
            502,
            "Could not retrieve the Beyond Presence interview transcript. Your interview is still available; retry.",
        ) from exc

    session = (
        db.query(ProviderSession)
        .filter_by(interview_id=interview.id)
        .order_by(ProviderSession.created_at.desc())
        .first()
    )
    if session and not session.ended_at:
        try:
            await provider.end_session(session.agent_id)
        except httpx.HTTPStatusError as exc:
            logger.exception("Could not close Beyond Presence managed interviewer")
            raise HTTPException(502, "Could not close the Beyond Presence interviewer. Please retry.") from exc
        except httpx.RequestError as exc:
            logger.exception("Could not reach Beyond Presence to close managed interviewer")
            raise HTTPException(502, "Could not reach Beyond Presence to close the interviewer. Please retry.") from exc
        session.ended_at = __import__("datetime").datetime.utcnow()
        db.commit()


@router.post("/{interview_id}/video/finish")
async def finish_video_segment(interview_id: str, db: Session = Depends(get_db),
                               session_token: str | None = Header(default=None, alias="X-Session-Token")):
    interview = db.get(Interview, interview_id)
    if not interview:
        raise HTTPException(404, "Interview not found")
    require_candidate(db.get(Candidate, interview.candidate_id), session_token)
    if interview.mode != "video":
        raise HTTPException(409, "This is not a video interview")
    await _finish_video_session(db, interview)
    interview.mode = "text"
    ensure_next_question(db, interview)
    return interview_status(db, interview_id)


@router.post("/{interview_id}/complete")
async def complete_interview(interview_id: str, db: Session = Depends(get_db),
                             session_token: str | None = Header(default=None, alias="X-Session-Token")):
    from app.services.report_service import build_report
    from app.models.entities import InterviewReport
    import json
    interview = db.get(Interview, interview_id)
    if not interview:
        raise HTTPException(404, "Interview not found")
    require_candidate(db.get(Candidate, interview.candidate_id), session_token)
    await _finish_video_session(db, interview)
    status = interview_status(db, interview_id)
    interview.status = "completed" if (
        (status["remaining_seconds"] == 0 and status["answered_count"] > 0)
        or status["answered_count"] == interview.question_count
    ) else "incomplete"
    interview.completed_at = __import__("datetime").datetime.utcnow()
    db.commit()
    data = build_report(db, interview)
    existing = db.query(InterviewReport).filter_by(interview_id=interview_id).first()
    if not existing:
        existing = InterviewReport(interview_id=interview_id)
        db.add(existing)
    existing.overall_score = data["overall_score"]
    existing.category_scores_json = json.dumps(data["category_scores"])
    existing.strengths_json = json.dumps(data["strengths"])
    existing.improvements_json = json.dumps(data["improvements"])
    existing.recommendations_json = json.dumps(data["recommendations"])
    db.commit()
    return data


@router.post("/{interview_id}/pause")
def pause_interview(interview_id: str, db: Session = Depends(get_db),
                    session_token: str | None = Header(default=None, alias="X-Session-Token")):
    interview = db.get(Interview, interview_id)
    if not interview:
        raise HTTPException(404, "Interview not found")
    require_candidate(db.get(Candidate, interview.candidate_id), session_token)
    if interview.status == "paused":
        return interview_status(db, interview_id)
    if interview.status != "in_progress":
        raise HTTPException(409, "Interview cannot be paused")
    if remaining_seconds(interview) <= 0:
        raise HTTPException(409, "The interview time limit has been reached")
    interview.status = "paused"
    interview.paused_at = datetime.utcnow()
    db.commit()
    return interview_status(db, interview_id)


@router.post("/{interview_id}/resume")
def resume_interview(interview_id: str, db: Session = Depends(get_db),
                     session_token: str | None = Header(default=None, alias="X-Session-Token")):
    interview = db.get(Interview, interview_id)
    if not interview:
        raise HTTPException(404, "Interview not found")
    require_candidate(db.get(Candidate, interview.candidate_id), session_token)
    if interview.status != "paused":
        raise HTTPException(409, "Interview is not paused")
    if remaining_seconds(interview) <= 0:
        raise HTTPException(409, "The interview time limit has been reached")
    if interview.paused_at:
        interview.paused_duration_seconds += max(
            0,
            int((datetime.utcnow() - interview.paused_at).total_seconds()),
        )
    interview.status = "in_progress"
    interview.paused_at = None
    db.commit()
    return interview_status(db, interview_id)


@router.delete("/{interview_id}", status_code=204)
def delete_interview(interview_id: str, db: Session = Depends(get_db),
                     session_token: str | None = Header(default=None, alias="X-Session-Token")):
    from app.models.entities import InterviewReport, InterviewAnswer, ProviderSession
    interview = db.get(Interview, interview_id)
    if not interview:
        raise HTTPException(404, "Interview not found")
    require_candidate(db.get(Candidate, interview.candidate_id), session_token)
    db.query(ProviderSession).filter_by(interview_id=interview_id).delete()
    db.query(InterviewReport).filter_by(interview_id=interview_id).delete()
    for question in interview.questions:
        db.query(InterviewAnswer).filter_by(question_id=question.id).delete()
        db.delete(question)
    db.delete(interview)
    db.commit()
    return None
