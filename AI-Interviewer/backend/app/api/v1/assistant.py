from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.api.v1.candidates import require_candidate
from app.db.database import get_db
from app.models.entities import Candidate
from app.providers.groq_provider import GroqProvider
from app.schemas.assistant import (
    AssistantChatRequest,
    AssistantChatResponse,
    DemoAssistantChatRequest,
)

router = APIRouter(prefix="/assistant", tags=["assistant"])

PRIYA_SYSTEM_PROMPT = (
    "You are Priya, a warm, professional AI interview-practice coach. "
    "Have a natural, useful conversation about interview preparation, communication, "
    "and career practice. Use the conversation history to remember what the user said. "
    "Keep replies supportive and concise, usually 2-5 sentences. Ask a relevant "
    "follow-up when it helps. Be transparent that you are an AI coach; do not claim "
    "to be a human recruiter or make hiring decisions. Do not invent the user's "
    "interview scores or private account data."
)


@router.post("/chat", response_model=AssistantChatResponse)
def chat_with_priya(
    payload: AssistantChatRequest,
    db: Session = Depends(get_db),
    session_token: str | None = Header(default=None, alias="X-Session-Token"),
):
    candidate = db.get(Candidate, payload.candidate_id)
    require_candidate(candidate, session_token)

    messages = [
        {"role": "system", "content": PRIYA_SYSTEM_PROMPT},
        *(turn.model_dump() for turn in payload.history),
        {"role": "user", "content": payload.message},
    ]
    try:
        response = GroqProvider().complete_chat(messages)
    except RuntimeError as error:
        raise HTTPException(503, str(error)) from error
    return AssistantChatResponse(message=response)


@router.post("/demo-chat", response_model=AssistantChatResponse)
def demo_chat_with_priya(payload: DemoAssistantChatRequest):
    """Public, account-free Priya demo chat. Requests are rate-limited by client IP."""
    messages = [
        {"role": "system", "content": PRIYA_SYSTEM_PROMPT + " This is a public demo: do not ask for passwords, contact details, or other sensitive personal information."},
        *(turn.model_dump() for turn in payload.history),
        {"role": "user", "content": payload.message},
    ]
    try:
        response = GroqProvider().complete_chat(messages)
    except RuntimeError as error:
        raise HTTPException(503, str(error)) from error
    return AssistantChatResponse(message=response)
