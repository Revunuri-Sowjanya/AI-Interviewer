import httpx
from datetime import datetime
from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from app.providers.beyond_presence import BeyondPresenceProvider
from app.providers.stt_provider import STTProvider
from app.db.database import get_db
from app.models.entities import Candidate, Interview, ProviderSession
from app.api.v1.candidates import require_candidate
from app.providers.tts_provider import TTSProvider
from app.services.video_interview_service import build_managed_agent_prompt
import logging

router = APIRouter(tags=["video"])
logger = logging.getLogger("ai_interviewer.video")

class VideoSessionCreate(BaseModel):
    candidate_id: str
    interview_id: str


class SpeechSynthesisRequest(BaseModel):
    candidate_id: str
    text: str


@router.get("/video/status")
async def get_video_status():
    return BeyondPresenceProvider().status()


@router.post("/video/sessions")
async def create_video_session(payload: VideoSessionCreate, db: Session = Depends(get_db),
                               session_token: str | None = Header(default=None, alias="X-Session-Token")):
    candidate = require_candidate(db.get(Candidate, payload.candidate_id), session_token)
    interview = db.get(Interview, payload.interview_id)
    if not interview or interview.candidate_id != candidate.id or interview.mode != "video":
        raise HTTPException(404, "Video interview not found")
    provider = BeyondPresenceProvider()
    status = provider.status()
    if not status["available"]:
        raise HTTPException(503, status["message"])
    prompt, greeting = build_managed_agent_prompt(interview)
    result = None
    try:
        result = await provider.create_session(
            f"Practice Interview - {interview.target_role}",
            prompt,
            greeting,
            interview.time_limit_minutes,
        )
        if not result.get("id") or not result.get("url") or result.get("mode") != "managed_agent":
            raise RuntimeError("Beyond Presence did not return a usable managed agent.")
        db.add(ProviderSession(
            agent_id=result["id"],
            candidate_id=candidate.id,
            interview_id=interview.id,
            agent_url=result["url"],
        ))
        interview.started_at = datetime.utcnow()
        db.commit()
    except httpx.HTTPStatusError as exc:
        db.rollback()
        logger.exception("Beyond Presence managed agent creation failed")
        if exc.response.status_code == 402:
            detail = "Beyond Presence plan or usage limits do not allow creating a managed interviewer."
        elif exc.response.status_code == 429:
            detail = "Beyond Presence has reached its concurrent-session limit. Please try again later."
        elif exc.response.status_code in (401, 403, 404):
            detail = "Beyond Presence rejected the API key or avatar configuration. Check the backend settings."
        else:
            detail = "Beyond Presence could not create the managed interviewer. Please try again."
        raise HTTPException(
            502,
            detail,
        ) from exc
    except (httpx.RequestError, RuntimeError):
        db.rollback()
        logger.exception("Beyond Presence managed agent creation failed")
        if result and result.get("id"):
            try:
                await provider.end_session(result["id"])
            except (httpx.HTTPStatusError, httpx.RequestError):
                logger.exception("Could not clean up an unused Beyond Presence managed agent")
        raise HTTPException(502, "Beyond Presence could not create the managed interviewer. Please try again.")
    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception("Could not save the Beyond Presence video session")
        if result and result.get("id"):
            try:
                await provider.end_session(result["id"])
            except (httpx.HTTPStatusError, httpx.RequestError):
                logger.exception("Could not clean up an unused Beyond Presence managed agent")
        raise HTTPException(500, "The video interviewer could not be saved. Please retry.") from exc
    result["interview_id"] = interview.id
    return result


@router.post("/video/sessions/{session_id}/end", status_code=204)
async def end_video_session(
    session_id: str,
    db: Session = Depends(get_db),
    session_token: str | None = Header(default=None, alias="X-Session-Token"),
):
    session = db.get(ProviderSession, session_id)
    if not session:
        raise HTTPException(404, "Video session not found")
    require_candidate(db.get(Candidate, session.candidate_id), session_token)
    if session.ended_at:
        return None
    try:
        await BeyondPresenceProvider().end_session(session.agent_id)
    except httpx.HTTPStatusError as exc:
        logger.exception("Beyond Presence managed agent cleanup failed")
        raise HTTPException(502, "Could not close the Beyond Presence interviewer. Please retry.") from exc
    except httpx.RequestError as exc:
        logger.exception("Beyond Presence managed agent cleanup failed")
        raise HTTPException(502, "Could not reach Beyond Presence to close the interviewer. Please retry.") from exc
    from datetime import datetime
    session.ended_at = datetime.utcnow()
    db.commit()


@router.post("/audio/transcribe")
async def transcribe_audio(
    candidate_id: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    session_token: str | None = Header(default=None, alias="X-Session-Token"),
):
    require_candidate(db.get(Candidate, candidate_id), session_token)
    if not file.content_type or not file.content_type.startswith("audio/"):
        raise HTTPException(415, "Upload an audio recording")
    audio = await file.read(10 * 1024 * 1024 + 1)
    if len(audio) > 10 * 1024 * 1024:
        raise HTTPException(413, "Audio recording exceeds the 10 MB limit")
    await file.seek(0)
    return await STTProvider().transcribe(file)


@router.post("/audio/synthesize")
async def synthesize_speech(
    payload: SpeechSynthesisRequest,
    db: Session = Depends(get_db),
    session_token: str | None = Header(default=None, alias="X-Session-Token"),
):
    require_candidate(db.get(Candidate, payload.candidate_id), session_token)
    return await TTSProvider().synthesize(payload.text[:2000])

