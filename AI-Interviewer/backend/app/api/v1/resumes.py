from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.core.config import settings, PRIVATE_UPLOAD_DIR
from app.core.security import random_storage_name
from app.db.database import get_db
from app.models.entities import Candidate, Resume
from app.schemas.common import ResumeProfile
from app.services.resume_parser import validate_pdf, extract_pdf_text
from app.services.resume_analyzer import analyze_resume
from app.api.v1.candidates import require_candidate

router = APIRouter(prefix="/resumes", tags=["resumes"])


@router.post("", status_code=201)
async def upload_resume(candidate_id: str = Form(...), file: UploadFile = File(...), db: Session = Depends(get_db),
                        session_token: str | None = Header(default=None, alias="X-Session-Token")):
    require_candidate(db.get(Candidate, candidate_id), session_token)
    data = await file.read(settings.max_resume_size_mb * 1024 * 1024 + 1)
    if len(data) > settings.max_resume_size_mb * 1024 * 1024:
        raise HTTPException(413, f"Resume exceeds the {settings.max_resume_size_mb} MB limit")
    try:
        validate_pdf(file.filename or "resume.pdf", file.content_type, data)
    except ValueError as exc:
        raise HTTPException(415, str(exc))
    storage_name = random_storage_name(file.filename or "resume.pdf")
    path = PRIVATE_UPLOAD_DIR / storage_name
    path.write_bytes(data)
    resume = Resume(candidate_id=candidate_id, original_filename=file.filename or "resume.pdf",
                    storage_key=storage_name, parse_status="processing")
    db.add(resume)
    db.commit()
    db.refresh(resume)
    try:
        text = extract_pdf_text(path)
        profile = analyze_resume(text)
        resume.extracted_text = text
        resume.parsed_profile_json = profile.model_dump_json()
        resume.parse_status = "parsed"
        db.commit()
    except ValueError as exc:
        resume.parse_status = "unreadable"
        db.commit()
        if path.exists():
            path.unlink()
        db.delete(resume)
        db.commit()
        raise HTTPException(422, str(exc))
    except Exception:
        resume.parse_status = "failed"
        db.commit()
        if path.exists():
            path.unlink()
        db.delete(resume)
        db.commit()
        raise HTTPException(422, "Resume could not be parsed")
    return {"id": resume.id, "parse_status": resume.parse_status, "profile": profile.model_dump()}


@router.get("/{resume_id}")
def get_resume(resume_id: str, db: Session = Depends(get_db),
               session_token: str | None = Header(default=None, alias="X-Session-Token")):
    resume = db.get(Resume, resume_id)
    if not resume or resume.deleted_at:
        raise HTTPException(404, "Resume not found")
    require_candidate(db.get(Candidate, resume.candidate_id), session_token)
    profile = ResumeProfile.model_validate_json(resume.parsed_profile_json) if resume.parsed_profile_json else ResumeProfile()
    return {"id": resume.id, "parse_status": resume.parse_status, "profile": profile.model_dump()}


@router.patch("/{resume_id}")
def update_resume(resume_id: str, profile: ResumeProfile, db: Session = Depends(get_db),
                  session_token: str | None = Header(default=None, alias="X-Session-Token")):
    resume = db.get(Resume, resume_id)
    if not resume or resume.deleted_at:
        raise HTTPException(404, "Resume not found")
    require_candidate(db.get(Candidate, resume.candidate_id), session_token)
    resume.parsed_profile_json = profile.model_dump_json()
    db.commit()
    return {"id": resume.id, "parse_status": resume.parse_status, "profile": profile.model_dump()}
