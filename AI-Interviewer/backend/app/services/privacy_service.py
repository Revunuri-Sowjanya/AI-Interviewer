from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.core.config import PRIVATE_UPLOAD_DIR
from app.models.entities import Candidate, Interview, InterviewAnswer, InterviewQuestion, InterviewReport, ProviderSession, Resume


def delete_candidate_data(db: Session, candidate: Candidate) -> None:
    db.query(ProviderSession).filter_by(candidate_id=candidate.id).delete()
    interviews = db.query(Interview).filter_by(candidate_id=candidate.id).all()
    for interview in interviews:
        db.query(InterviewReport).filter_by(interview_id=interview.id).delete()
        for question in interview.questions:
            db.query(InterviewAnswer).filter_by(question_id=question.id).delete()
            db.delete(question)
        db.delete(interview)
    resumes = db.query(Resume).filter_by(candidate_id=candidate.id).all()
    for resume in resumes:
        path = PRIVATE_UPLOAD_DIR / resume.storage_key
        if path.exists():
            path.unlink()
        db.delete(resume)
    db.delete(candidate)


def cleanup_expired_data(db: Session, retention_days: int) -> None:
    cutoff = datetime.utcnow() - timedelta(days=retention_days)
    expired_candidates = db.query(Candidate).filter(Candidate.created_at < cutoff).all()
    for candidate in expired_candidates:
        delete_candidate_data(db, candidate)

    expired_interviews = db.query(Interview).filter(Interview.started_at < cutoff).all()
    for interview in expired_interviews:
        db.query(InterviewReport).filter_by(interview_id=interview.id).delete()
        for question in interview.questions:
            db.query(InterviewAnswer).filter_by(question_id=question.id).delete()
            db.delete(question)
        db.delete(interview)

    expired_resumes = db.query(Resume).filter(Resume.created_at < cutoff).all()
    for resume in expired_resumes:
        path = PRIVATE_UPLOAD_DIR / resume.storage_key
        if path.exists():
            path.unlink()
        db.delete(resume)
    db.commit()
