import json
from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.entities import Candidate, Interview, InterviewReport
from app.api.v1.candidates import require_candidate
from app.services.report_service import build_report

router = APIRouter(tags=["reports"])


@router.get("/interviews/{interview_id}/report")
def get_report(interview_id: str, db: Session = Depends(get_db),
               session_token: str | None = Header(default=None, alias="X-Session-Token")):
    interview = db.get(Interview, interview_id)
    if not interview:
        raise HTTPException(404, "Interview not found")
    require_candidate(db.get(Candidate, interview.candidate_id), session_token)
    if interview.status not in ("completed", "incomplete"):
        raise HTTPException(409, "The interview report is not ready")
    report = db.query(InterviewReport).filter_by(interview_id=interview_id).first()
    data = build_report(db, interview)
    candidate = db.get(Candidate, interview.candidate_id)
    return {
        "interview_id": interview_id,
        "candidate_name": candidate.display_name if candidate else "",
        "target_role": interview.target_role,
        "mode": interview.mode,
        "experience_level": interview.experience_level,
        "time_limit_minutes": interview.time_limit_minutes,
        "started_at": interview.started_at,
        "completed_at": interview.completed_at,
        "completion_status": interview.status,
        **data,
    }
