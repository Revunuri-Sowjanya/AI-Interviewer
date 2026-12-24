from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.entities import Candidate, Interview, InterviewAnswer, InterviewQuestion, InterviewReport, ProviderSession
from app.schemas.common import CandidateCreate, CandidateResponse
from app.core.security import create_session_token, token_matches
from app.services.privacy_service import delete_candidate_data

router = APIRouter(prefix="/candidates", tags=["candidates"])


@router.post("", response_model=CandidateResponse, status_code=201)
def create_candidate(payload: CandidateCreate, db: Session = Depends(get_db)):
    if not payload.privacy_acknowledged:
        raise HTTPException(400, "Privacy and practice-use acknowledgment is required")
    token, token_hash = create_session_token()
    candidate = Candidate(display_name=payload.display_name.strip(), privacy_acknowledged=True,
                          session_token_hash=token_hash)
    db.add(candidate)
    db.commit()
    db.refresh(candidate)
    return CandidateResponse(id=candidate.id, display_name=candidate.display_name, session_token=token)


def require_candidate(candidate: Candidate | None, session_token: str | None) -> Candidate:
    if not candidate or not token_matches(session_token, candidate.session_token_hash):
        raise HTTPException(404, "Resource not found")
    return candidate


@router.delete("/{candidate_id}", status_code=204)
def delete_candidate(candidate_id: str, db: Session = Depends(get_db),
                     session_token: str | None = Header(default=None, alias="X-Session-Token")):
    candidate = require_candidate(db.get(Candidate, candidate_id), session_token)
    delete_candidate_data(db, candidate)
    db.commit()


@router.get("/{candidate_id}/interviews")
def list_candidate_interviews(
    candidate_id: str,
    db: Session = Depends(get_db),
    session_token: str | None = Header(default=None, alias="X-Session-Token"),
):
    candidate = require_candidate(db.get(Candidate, candidate_id), session_token)
    interviews = (
        db.query(Interview)
        .filter_by(candidate_id=candidate.id)
        .order_by(Interview.started_at.desc())
        .all()
    )
    results = []
    for interview in interviews:
        report = db.query(InterviewReport).filter_by(interview_id=interview.id).first()
        provider_session = (
            db.query(ProviderSession)
            .filter_by(interview_id=interview.id, ended_at=None)
            .order_by(ProviderSession.created_at.desc())
            .first()
        )
        answered_count = (
            db.query(InterviewAnswer)
            .join(InterviewQuestion, InterviewAnswer.question_id == InterviewQuestion.id)
            .filter(InterviewQuestion.interview_id == interview.id)
            .count()
        )
        results.append({
            "id": interview.id,
            "target_role": interview.target_role,
            "mode": interview.mode,
            "status": interview.status,
            "started_at": interview.started_at.isoformat(),
            "time_limit_minutes": interview.time_limit_minutes,
            "question_count": interview.question_count,
            "answered_count": answered_count,
            "overall_score": report.overall_score if report else None,
            "video_session_id": provider_session.agent_id if provider_session else None,
            "video_session_url": provider_session.agent_url if provider_session else None,
        })
    return results
