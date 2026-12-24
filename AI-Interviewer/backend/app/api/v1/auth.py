import hashlib
import hmac
import logging
import secrets
from datetime import datetime, timedelta
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import create_session_token, hash_password, verify_password
from app.db.database import get_db
from app.models.entities import Candidate
from app.schemas.auth import AccountProfile, AccountResponse, LoginRequest, RegisterRequest
from app.api.v1.candidates import require_candidate

router = APIRouter(prefix="/auth", tags=["authentication"])
logger = logging.getLogger("ai_interviewer.auth")
GOOGLE_STATE_COOKIE = "google_oauth_state"
GOOGLE_STATE_TTL_SECONDS = 600
GOOGLE_EXCHANGE_TTL = timedelta(minutes=1)
_google_exchange_codes: dict[str, tuple[str, str, datetime]] = {}


class GoogleCodeExchange(BaseModel):
    code: str = Field(min_length=32, max_length=128)


def _account_response(candidate: Candidate, session_token: str) -> AccountResponse:
    return AccountResponse(
        id=candidate.id,
        display_name=candidate.display_name,
        email=candidate.email or "",
        session_token=session_token,
    )


def _google_enabled() -> bool:
    return bool(settings.google_client_id and settings.google_client_secret)


def _google_callback_redirect(error: str, *, clear_cookie: bool = True) -> RedirectResponse:
    response = RedirectResponse(
        f"{settings.frontend_base_url.rstrip('/')}/auth/callback#error={error}",
        status_code=302,
    )
    response.headers["Cache-Control"] = "no-store"
    if clear_cookie:
        response.delete_cookie(
            GOOGLE_STATE_COOKIE,
            path="/api/v1/auth/google",
            secure=settings.app_env == "production",
            httponly=True,
            samesite="lax",
        )
    return response


@router.get("/providers")
def auth_providers():
    return {"email_enabled": True, "google_enabled": _google_enabled()}


@router.get("/google/start")
def start_google_sign_in(privacy_acknowledged: bool = False):
    if not _google_enabled():
        raise HTTPException(503, "Google sign-in is not configured on this server.")
    if not privacy_acknowledged:
        raise HTTPException(400, "Privacy acknowledgment is required to continue with Google.")

    state = secrets.token_urlsafe(32)
    authorization_url = "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode({
        "client_id": settings.google_client_id,
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": "openid email profile",
        "state": state,
        "prompt": "select_account",
    })
    response = RedirectResponse(authorization_url, status_code=302)
    response.set_cookie(
        GOOGLE_STATE_COOKIE,
        state,
        max_age=GOOGLE_STATE_TTL_SECONDS,
        path="/api/v1/auth/google",
        secure=settings.app_env == "production",
        httponly=True,
        samesite="lax",
    )
    response.headers["Cache-Control"] = "no-store"
    return response


@router.get("/google/callback")
async def google_sign_in_callback(
    request: Request,
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
    db: Session = Depends(get_db),
):
    state_cookie = request.cookies.get(GOOGLE_STATE_COOKIE, "")
    if not state or not state_cookie or not hmac.compare_digest(state, state_cookie):
        return _google_callback_redirect("oauth_state_invalid")
    if error:
        return _google_callback_redirect("google_access_denied")
    if not code:
        return _google_callback_redirect("google_auth_failed")
    if not _google_enabled():
        return _google_callback_redirect("google_not_configured")

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            token_response = await client.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "code": code,
                    "client_id": settings.google_client_id,
                    "client_secret": settings.google_client_secret,
                    "redirect_uri": settings.google_redirect_uri,
                    "grant_type": "authorization_code",
                },
            )
            token_response.raise_for_status()
            token_data = token_response.json()
            if not isinstance(token_data, dict):
                return _google_callback_redirect("google_auth_failed")
            access_token = token_data.get("access_token")
            if not isinstance(access_token, str) or not access_token:
                return _google_callback_redirect("google_auth_failed")

            profile_response = await client.get(
                "https://openidconnect.googleapis.com/v1/userinfo",
                headers={"Authorization": f"Bearer {access_token}"},
            )
            profile_response.raise_for_status()
            google_profile = profile_response.json()
    except (httpx.HTTPError, ValueError):
        logger.exception("Google sign-in provider request failed")
        return _google_callback_redirect("google_auth_failed")

    if not isinstance(google_profile, dict):
        return _google_callback_redirect("google_profile_incomplete")
    email = google_profile.get("email")
    if google_profile.get("email_verified") is not True or not isinstance(email, str):
        return _google_callback_redirect("google_email_unverified")
    email = email.strip().lower()
    if "@" not in email or len(email) > 254:
        return _google_callback_redirect("google_profile_incomplete")

    candidate = db.query(Candidate).filter(Candidate.email == email).first()
    if not candidate:
        display_name = google_profile.get("name")
        if not isinstance(display_name, str) or not display_name.strip():
            display_name = email.split("@", 1)[0]
        candidate = Candidate(
            display_name=display_name.strip()[:100],
            email=email,
            password_hash=None,
            privacy_acknowledged=True,
        )
        db.add(candidate)
        try:
            db.flush()
        except IntegrityError:
            db.rollback()
            candidate = db.query(Candidate).filter(Candidate.email == email).first()
            if not candidate:
                logger.exception("Google account could not be created")
                return _google_callback_redirect("google_account_failed")

    session_token, token_hash = create_session_token()
    candidate.session_token_hash = token_hash
    try:
        db.commit()
        db.refresh(candidate)
    except IntegrityError:
        db.rollback()
        logger.exception("Google account session could not be created")
        return _google_callback_redirect("google_account_failed")

    now = datetime.utcnow()
    for existing_code in [
        key for key, (_, _, expires_at) in _google_exchange_codes.items()
        if expires_at <= now
    ]:
        _google_exchange_codes.pop(existing_code, None)
    exchange_code = secrets.token_urlsafe(32)
    _google_exchange_codes[exchange_code] = (
        candidate.id,
        session_token,
        now + GOOGLE_EXCHANGE_TTL,
    )
    response = RedirectResponse(
        f"{settings.frontend_base_url.rstrip('/')}/auth/callback#code={exchange_code}",
        status_code=302,
    )
    response.headers["Cache-Control"] = "no-store"
    response.delete_cookie(
        GOOGLE_STATE_COOKIE,
        path="/api/v1/auth/google",
        secure=settings.app_env == "production",
        httponly=True,
        samesite="lax",
    )
    return response


@router.post("/google/exchange", response_model=AccountResponse)
def exchange_google_sign_in_code(
    payload: GoogleCodeExchange,
    db: Session = Depends(get_db),
):
    exchange = _google_exchange_codes.pop(payload.code, None)
    if not exchange or exchange[2] <= datetime.utcnow():
        raise HTTPException(401, "Google sign-in has expired. Please try again.")
    candidate_id, session_token, _ = exchange
    candidate = db.get(Candidate, candidate_id)
    if not candidate or not candidate.email:
        raise HTTPException(401, "Google sign-in could not be completed. Please try again.")
    return _account_response(candidate, session_token)


@router.post("/register", response_model=AccountResponse, status_code=201)
def register(
    payload: RegisterRequest,
    db: Session = Depends(get_db),
    presented_token: str | None = Header(default=None, alias="X-Session-Token"),
):
    if not payload.privacy_acknowledged:
        raise HTTPException(400, "Privacy and practice-use acknowledgment is required")

    new_session_token, token_hash = create_session_token()
    if payload.legacy_candidate_id:
        candidate = require_candidate(
            db.get(Candidate, payload.legacy_candidate_id),
            presented_token,
        )
        if candidate.email:
            raise HTTPException(409, "This candidate already has an account; sign in instead")
        candidate.display_name = payload.display_name
        candidate.email = payload.email
        candidate.password_hash = hash_password(payload.password)
        candidate.privacy_acknowledged = True
        candidate.session_token_hash = token_hash
    else:
        candidate = Candidate(
            display_name=payload.display_name,
            email=payload.email,
            password_hash=hash_password(payload.password),
            privacy_acknowledged=True,
            session_token_hash=token_hash,
        )
        db.add(candidate)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "An account with this email already exists") from exc
    db.refresh(candidate)
    return _account_response(candidate, new_session_token)


@router.post("/login", response_model=AccountResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    candidate = db.query(Candidate).filter(Candidate.email == payload.email).first()
    valid_password = verify_password(
        payload.password,
        candidate.password_hash if candidate else None,
    )
    if not candidate:
        raise HTTPException(401, "User doesn't exist")
    if not candidate.password_hash or not valid_password:
        raise HTTPException(401, "Invalid email or password")

    session_token, token_hash = create_session_token()
    candidate.session_token_hash = token_hash
    db.commit()
    return _account_response(candidate, session_token)


@router.get("/me/{candidate_id}", response_model=AccountProfile)
def get_account(
    candidate_id: str,
    db: Session = Depends(get_db),
    session_token: str | None = Header(default=None, alias="X-Session-Token"),
):
    candidate = require_candidate(db.get(Candidate, candidate_id), session_token)
    return AccountProfile(
        id=candidate.id,
        display_name=candidate.display_name,
        email=candidate.email,
    )


@router.post("/logout/{candidate_id}", status_code=204)
def logout(
    candidate_id: str,
    db: Session = Depends(get_db),
    session_token: str | None = Header(default=None, alias="X-Session-Token"),
):
    candidate = require_candidate(db.get(Candidate, candidate_id), session_token)
    candidate.session_token_hash = hashlib.sha256(secrets.token_bytes(32)).hexdigest()
    db.commit()
    return Response(status_code=204)
