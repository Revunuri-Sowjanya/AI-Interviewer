
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from datetime import datetime, timedelta
import asyncio
import uuid
import logging
from contextlib import asynccontextmanager

from app.api.v1 import candidates, resumes, interviews, answers, reports, video, auth, assistant
from app.db.database import Base, engine
from app.core.config import settings
from app.services.privacy_service import cleanup_expired_data

Base.metadata.create_all(bind=engine)


def ensure_schema():
    with engine.begin() as connection:
        if settings.database_url.startswith("sqlite"):
            candidate_columns = {row[1] for row in connection.exec_driver_sql("PRAGMA table_info(candidates)").all()}
            if "privacy_acknowledged" not in candidate_columns:
                connection.exec_driver_sql("ALTER TABLE candidates ADD COLUMN privacy_acknowledged BOOLEAN DEFAULT 0")
            if "session_token_hash" not in candidate_columns:
                connection.exec_driver_sql("ALTER TABLE candidates ADD COLUMN session_token_hash VARCHAR(64) NOT NULL DEFAULT ''")
            if "email" not in candidate_columns:
                connection.exec_driver_sql("ALTER TABLE candidates ADD COLUMN email VARCHAR(254)")
            if "password_hash" not in candidate_columns:
                connection.exec_driver_sql("ALTER TABLE candidates ADD COLUMN password_hash VARCHAR(256)")
            connection.exec_driver_sql(
                "CREATE UNIQUE INDEX IF NOT EXISTS uq_candidates_email ON candidates(email)"
            )
            interview_columns = {row[1] for row in connection.exec_driver_sql("PRAGMA table_info(interviews)").all()}
            if "paused_at" not in interview_columns:
                connection.exec_driver_sql("ALTER TABLE interviews ADD COLUMN paused_at DATETIME")
            if "follow_up_count" not in interview_columns:
                connection.exec_driver_sql("ALTER TABLE interviews ADD COLUMN follow_up_count INTEGER DEFAULT 0")
            if "time_limit_minutes" not in interview_columns:
                connection.exec_driver_sql("ALTER TABLE interviews ADD COLUMN time_limit_minutes INTEGER NOT NULL DEFAULT 15")
            if "paused_duration_seconds" not in interview_columns:
                connection.exec_driver_sql("ALTER TABLE interviews ADD COLUMN paused_duration_seconds INTEGER NOT NULL DEFAULT 0")
            answer_columns = {row[1] for row in connection.exec_driver_sql("PRAGMA table_info(interview_answers)").all()}
            if "follow_up_text" not in answer_columns:
                connection.exec_driver_sql("ALTER TABLE interview_answers ADD COLUMN follow_up_text TEXT")
            if "follow_up_answered" not in answer_columns:
                connection.exec_driver_sql("ALTER TABLE interview_answers ADD COLUMN follow_up_answered BOOLEAN DEFAULT 1")
            provider_columns = {row[1] for row in connection.exec_driver_sql("PRAGMA table_info(provider_sessions)").all()}
            if "interview_id" not in provider_columns:
                connection.exec_driver_sql("ALTER TABLE provider_sessions ADD COLUMN interview_id VARCHAR")
            if "conversation_id" not in provider_columns:
                connection.exec_driver_sql("ALTER TABLE provider_sessions ADD COLUMN conversation_id VARCHAR")


ensure_schema()


logger = logging.getLogger("ai_interviewer.retention")


async def retention_worker():
    from app.db.database import SessionLocal
    while True:
        db = SessionLocal()
        try:
            try:
                cleanup_expired_data(db, settings.session_retention_days)
            except Exception:
                db.rollback()
                logger.exception("Retention cleanup failed")
        finally:
            db.close()
        await asyncio.sleep(60 * 60)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.retention_task = asyncio.create_task(retention_worker())
    try:
        yield
    finally:
        app.state.retention_task.cancel()
        try:
            await app.state.retention_task
        except asyncio.CancelledError:
            pass


app = FastAPI(title="AI Interviewer", version="1.0", lifespan=lifespan)

# CORS configuration: allow local development and deployed Vercel frontend
allowed_origins = {
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://ai-interviewer-phi-flax.vercel.app",
}
allowed_origins.add(settings.frontend_base_url.rstrip("/"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=sorted(allowed_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


_rate_windows: dict[str, list[datetime]] = {}


@app.middleware("http")
async def bounded_rate_limit(request: Request, call_next):
    if request.method in {"POST", "PATCH", "DELETE"}:
        key = f"{request.client.host if request.client else 'unknown'}:{request.url.path}"
        now = datetime.utcnow()
        window = [stamp for stamp in _rate_windows.get(key, []) if now - stamp < timedelta(minutes=1)]
        limit = 20
        if request.url.path.endswith(("/auth/login", "/auth/register")):
            limit = 5
        if request.url.path.startswith("/api/v1/resumes") or "/answers" in request.url.path:
            limit = 10
        if len(window) >= limit:
            return JSONResponse(status_code=429, content={"detail": "Too many requests. Please wait before retrying."})
        window.append(now)
        _rate_windows[key] = window
    return await call_next(request)


@app.middleware("http")
async def request_context(request: Request, call_next):
    request_id = request.headers.get("x-request-id") or str(uuid.uuid4())
    response = await call_next(request)
    response.headers["x-request-id"] = request_id
    return response


app.include_router(candidates.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")
app.include_router(assistant.router, prefix="/api/v1")
app.include_router(resumes.router, prefix="/api/v1")
app.include_router(interviews.router, prefix="/api/v1")
app.include_router(answers.router, prefix="/api/v1")
app.include_router(reports.router, prefix="/api/v1")
app.include_router(video.router, prefix="/api/v1")


@app.exception_handler(Exception)
async def unhandled_error(request: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"detail": "An unexpected server error occurred", "request_id": request.headers.get("x-request-id")})
