import asyncio
import threading
import httpx
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.core.config import settings
from app.db.database import Base
from app.models.entities import Candidate, Interview, InterviewAnswer, InterviewQuestion, ProviderSession
from app.providers.beyond_presence import BeyondPresenceProvider
from app.services.video_interview_service import (
    _answers_by_question,
    build_managed_agent_prompt,
    sync_managed_agent_answers,
)


def test_provider_only_requires_beyond_presence_key_and_avatar(monkeypatch):
    monkeypatch.setattr(settings, "beyond_presence_api_key", "test-key")
    monkeypatch.setattr(settings, "beyond_presence_avatar_id", "avatar-id")

    status = BeyondPresenceProvider().status()

    assert status["available"] is True
    assert status["mode"] == "managed_agent"
    assert status["missing_configuration"] == []

    monkeypatch.setattr(settings, "beyond_presence_api_key", "")
    status = BeyondPresenceProvider().status()
    assert status["available"] is False
    assert status["missing_configuration"] == ["BEYOND_PRESENCE_API_KEY"]


def test_create_session_uses_avatar_and_returns_managed_room(monkeypatch):
    monkeypatch.setattr(settings, "beyond_presence_api_key", "test-key")
    monkeypatch.setattr(settings, "beyond_presence_avatar_id", "avatar-id")
    monkeypatch.setattr(settings, "beyond_presence_api_url", "https://api.bey.dev/v1")
    captured = {}

    class FakeAsyncClient:
        def __init__(self, **_kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args):
            return None

        async def post(self, url, headers, json):
            captured.update(url=url, headers=headers, payload=json)
            return httpx.Response(
                201,
                json={"id": "agent-123"},
                request=httpx.Request("POST", url),
            )

    monkeypatch.setattr(httpx, "AsyncClient", FakeAsyncClient)
    result = asyncio.run(BeyondPresenceProvider().create_session("Practice interview", "Prompt", "Hello"))

    assert captured["url"] == "https://api.bey.dev/v1/agents"
    assert captured["headers"] == {"x-api-key": "test-key"}
    assert captured["payload"]["avatar_id"] == "avatar-id"
    assert captured["payload"]["system_prompt"] == "Prompt"
    assert captured["payload"]["max_session_length_minutes"] == 15
    assert result == {
        "id": "agent-123",
        "url": "https://bey.chat/agent-123",
        "mode": "managed_agent",
        "configured": True,
        "available": True,
    }


def test_managed_agent_prompt_starts_with_first_planned_question():
    question = InterviewQuestion(
        sequence_number=1,
        question_text="How do you debug a production issue?",
    )
    interview = type(
        "InterviewStub",
        (),
        {
            "questions": [question],
            "target_role": "Backend Engineer",
            "experience_level": "mid_level",
            "time_limit_minutes": 15,
        },
    )()

    prompt, greeting = build_managed_agent_prompt(interview)

    assert "exact order" in prompt
    assert "15 minutes" in prompt
    assert "until the candidate asks to stop or time is nearly up" in prompt
    assert question.question_text in prompt
    assert question.question_text in greeting


def test_video_transcript_groups_follow_up_answers_with_the_planned_question():
    first = InterviewQuestion(id="q1", sequence_number=1, question_text="Describe a challenge you solved.")
    second = InterviewQuestion(id="q2", sequence_number=2, question_text="How do you test your code?")
    mapped = _answers_by_question(
        [first, second],
        [
            {"sender": "ai", "message": "Let's begin. Describe a challenge you solved."},
            {"sender": "user", "message": "I fixed a production issue."},
            {"sender": "ai", "message": "What did you learn from that challenge?"},
            {"sender": "user", "message": "I added monitoring and tests."},
            {"sender": "ai", "message": "How do you test your code?"},
            {"sender": "user", "message": "I use unit tests and integration tests."},
        ],
    )

    assert mapped == {
        "q1": "I fixed a production issue.\n\nI added monitoring and tests.",
        "q2": "I use unit tests and integration tests.",
    }


def test_video_answers_are_evaluated_concurrently(monkeypatch):
    import app.services.video_interview_service as video_service

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)
    db = session_factory()
    barrier = threading.Barrier(2)

    class FakeProvider:
        async def get_conversation_messages(self, _conversation_id):
            return [
                {"sender": "ai", "message": "Describe challenge one?"},
                {"sender": "user", "message": "I fixed a production issue."},
                {"sender": "ai", "message": "Describe challenge two?"},
                {"sender": "user", "message": "I improved the test coverage."},
            ]

    def evaluate(question, _answer):
        barrier.wait(timeout=2)
        return {
            "question_id": question["id"],
            "score": 4,
            "max_score": 5,
            "communication_score": 4,
            "strengths": [],
            "improvements": [],
            "not_assessed": False,
            "evaluation_source": "test",
        }

    monkeypatch.setattr(video_service, "evaluate_answer", evaluate)
    candidate = Candidate(display_name="Video Test", session_token_hash="")
    db.add(candidate)
    db.flush()
    interview = Interview(
        candidate_id=candidate.id,
        target_role="Engineer",
        mode="video",
        question_count=2,
        time_limit_minutes=15,
        status="in_progress",
    )
    db.add(interview)
    db.flush()
    questions = [
        InterviewQuestion(
            interview_id=interview.id,
            sequence_number=index,
            category="behavioral",
            competency="communication",
            difficulty="medium",
            question_text=f"Describe challenge {word}?",
            evaluation_criteria_json='["Clear response"]',
        )
        for index, word in enumerate(("one", "two"), 1)
    ]
    db.add_all(questions)
    db.add(ProviderSession(
        agent_id="agent-1",
        candidate_id=candidate.id,
        interview_id=interview.id,
        agent_url="https://example.test/agent-1",
        conversation_id="conversation-1",
    ))
    db.commit()

    try:
        imported = asyncio.run(
            sync_managed_agent_answers(db, interview, FakeProvider())
        )
        assert imported == 2
        assert db.query(InterviewAnswer).count() == 2
    finally:
        db.close()
        Base.metadata.drop_all(engine)
        engine.dispose()
