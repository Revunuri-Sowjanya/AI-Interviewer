import uuid
import threading
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_create_candidate():
    response = client.post("/api/v1/candidates", json={"display_name": "Test Candidate", "privacy_acknowledged": True})
    assert response.status_code == 201
    assert response.json()["display_name"] == "Test Candidate"


def test_interview_resources_require_candidate_token():
    candidate = client.post(
        "/api/v1/candidates",
        json={"display_name": "Private Candidate", "privacy_acknowledged": True},
    ).json()
    body = {
        "candidate_id": candidate["id"],
        "target_role": "Python Developer",
        "experience_level": "fresher",
        "mode": "text",
        "question_count": 5,
    }
    denied = client.post("/api/v1/interviews", json=body)
    assert denied.status_code == 404

    headers = {"X-Session-Token": candidate["session_token"]}
    created = client.post("/api/v1/interviews", json=body, headers=headers)
    assert created.status_code == 201
    interview_id = created.json()["id"]
    assert client.get(f"/api/v1/interviews/{interview_id}").status_code == 404
    assert client.get(f"/api/v1/interviews/{interview_id}", headers=headers).status_code == 200


def test_candidate_delete_requires_token_and_removes_candidate():
    candidate = client.post(
        "/api/v1/candidates",
        json={"display_name": "Delete Candidate", "privacy_acknowledged": True},
    ).json()
    path = f"/api/v1/candidates/{candidate['id']}"
    assert client.delete(path).status_code == 404
    assert client.delete(path, headers={"X-Session-Token": candidate["session_token"]}).status_code == 204
    assert client.post(
        "/api/v1/interviews",
        json={
            "candidate_id": candidate["id"],
            "target_role": "Engineer",
            "question_count": 5,
        },
        headers={"X-Session-Token": candidate["session_token"]},
    ).status_code == 404


def test_failed_answer_evaluation_can_be_retried(monkeypatch):
    candidate = client.post(
        "/api/v1/candidates",
        json={"display_name": "Retry Candidate", "privacy_acknowledged": True},
    ).json()
    headers = {"X-Session-Token": candidate["session_token"]}
    interview = client.post(
        "/api/v1/interviews",
        json={
            "candidate_id": candidate["id"],
            "target_role": "Python Developer",
            "experience_level": "fresher",
            "mode": "text",
            "question_count": 5,
        },
        headers=headers,
    ).json()

    import app.api.v1.answers as answers_api
    monkeypatch.setattr(answers_api, "evaluate_answer", lambda *_args: (_ for _ in ()).throw(RuntimeError("provider down")))
    submitted = client.post(
        f"/api/v1/interviews/{interview['id']}/answers",
        json={"answer_text": "I described the situation, the approach, implementation choices, and what I learned."},
        headers=headers,
    )
    assert submitted.status_code == 200
    assert submitted.json()["evaluation_status"] == "error"
    assert submitted.json()["interview"]["answered_count"] == 0

    monkeypatch.setattr(
        answers_api,
        "evaluate_answer",
        lambda question, _answer: {
            "question_id": question["id"],
            "score": 4,
            "max_score": 5,
            "communication_score": 4,
            "evidence": "Specific reasoning and learning.",
            "strengths": ["Explained the approach"],
            "improvements": [],
            "not_assessed": False,
        },
    )
    retried = client.post(
        f"/api/v1/interviews/{interview['id']}/answers/retry-evaluation",
        headers=headers,
    )
    assert retried.status_code == 200
    assert retried.json()["evaluation"]["score"] == 4
    assert retried.json()["interview"]["answered_count"] == 1


def test_answer_evaluation_and_follow_up_run_concurrently(monkeypatch):
    import app.api.v1.answers as answers_api
    import app.api.v1.interviews as interviews_api

    planned_questions = [
        {
            "category": "behavioral",
            "competency": "communication",
            "difficulty": "medium",
            "question": f"Question {index}?",
            "evaluation_criteria": ["Clear response"],
        }
        for index in range(1, 6)
    ]
    monkeypatch.setattr(interviews_api, "make_plan", lambda *_args: planned_questions)
    barrier = threading.Barrier(2)

    def evaluate(question, _answer):
        barrier.wait(timeout=2)
        return {
            "question_id": question["id"],
            "score": 4,
            "max_score": 5,
            "communication_score": 4,
            "evidence": "Explained the approach.",
            "strengths": ["Clear reasoning"],
            "improvements": [],
            "not_assessed": False,
        }

    def decide_follow_up(*_args):
        barrier.wait(timeout=2)
        return None

    monkeypatch.setattr(answers_api, "evaluate_answer", evaluate)
    monkeypatch.setattr(answers_api, "decide_follow_up", decide_follow_up)
    candidate = client.post(
        "/api/v1/candidates",
        json={"display_name": "Concurrent Evaluation Candidate", "privacy_acknowledged": True},
    ).json()
    headers = {"X-Session-Token": candidate["session_token"]}
    interview = client.post(
        "/api/v1/interviews",
        json={
            "candidate_id": candidate["id"],
            "target_role": "Engineer",
            "mode": "text",
            "question_count": 5,
        },
        headers=headers,
    ).json()

    response = client.post(
        f"/api/v1/interviews/{interview['id']}/answers",
        json={"answer_text": "I investigated the issue and verified the fix."},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["evaluation_status"] == "evaluated"
    assert response.json()["interview"]["answered_count"] == 1


def test_video_session_requires_only_beyond_presence_configuration(monkeypatch):
    from app.core.config import settings
    import app.api.v1.interviews as interviews_api

    monkeypatch.setattr(settings, "beyond_presence_api_key", "")
    monkeypatch.setattr(settings, "beyond_presence_avatar_id", "")
    monkeypatch.setattr(
        interviews_api,
        "make_plan",
        lambda *_args: [
            {"category": "behavioral", "competency": "communication", "difficulty": "medium",
             "question": f"Question {index}?", "evaluation_criteria": ["Clear response"]}
            for index in range(1, 6)
        ],
    )
    candidate = client.post(
        "/api/v1/candidates",
        json={"display_name": "Video Candidate", "privacy_acknowledged": True},
    ).json()
    headers = {"X-Session-Token": candidate["session_token"]}
    interview = client.post(
        "/api/v1/interviews",
        json={
            "candidate_id": candidate["id"],
            "target_role": "Engineer",
            "mode": "video",
            "question_count": 5,
        },
        headers=headers,
    ).json()
    status = client.get("/api/v1/video/status")
    assert status.status_code == 200
    assert status.json()["available"] is False
    assert status.json()["missing_configuration"] == [
        "BEYOND_PRESENCE_API_KEY",
        "BEYOND_PRESENCE_AVATAR_ID",
    ]

    response = client.post(
        "/api/v1/video/sessions",
        json={"candidate_id": candidate["id"], "interview_id": interview["id"]},
        headers=headers,
    )
    assert response.status_code == 503
    assert "BEYOND_PRESENCE_API_KEY" in response.json()["detail"]


def test_video_completion_scores_managed_agent_transcript(monkeypatch):
    from app.core.config import settings
    from app.providers.beyond_presence import BeyondPresenceProvider
    import app.api.v1.interviews as interviews_api
    import app.services.video_interview_service as transcript_service

    monkeypatch.setattr(settings, "beyond_presence_api_key", "test-key")
    monkeypatch.setattr(settings, "beyond_presence_avatar_id", "avatar-id")
    monkeypatch.setattr(
        interviews_api,
        "make_plan",
        lambda *_args: [
            {"category": "behavioral", "competency": "communication", "difficulty": "medium",
             "question": f"Question {index}?", "evaluation_criteria": ["Clear response"]}
            for index in range(1, 6)
        ],
    )
    candidate = client.post(
        "/api/v1/candidates",
        json={"display_name": "Video Transcript Candidate", "privacy_acknowledged": True},
    ).json()
    headers = {"X-Session-Token": candidate["session_token"]}
    interview = client.post(
        "/api/v1/interviews",
        json={
            "candidate_id": candidate["id"],
            "target_role": "Engineer",
            "mode": "video",
            "question_count": 5,
        },
        headers=headers,
    ).json()
    agent_id = f"test-agent-{uuid.uuid4()}"

    async def create_session(self, _name, system_prompt, greeting, time_limit_minutes):
        assert time_limit_minutes == 15
        assert "Question 1?" in system_prompt
        assert "Question 1?" in greeting
        return {
            "id": agent_id,
            "url": f"https://bey.chat/{agent_id}",
            "mode": "managed_agent",
            "configured": True,
            "available": True,
        }

    async def latest_conversation(self, requested_agent_id):
        assert requested_agent_id == agent_id
        return {"id": "conversation-1", "agent_id": requested_agent_id}

    async def conversation_messages(self, conversation_id):
        assert conversation_id == "conversation-1"
        return [
            {"sender": "ai", "message": "Question 1?"},
            {"sender": "user", "message": "I solved a production issue by adding monitoring."},
            {"sender": "ai", "message": "What changed after you added monitoring?"},
            {"sender": "user", "message": "The team detected errors sooner."},
            {"sender": "ai", "message": "Question 2?"},
            {"sender": "user", "message": "I use unit tests and integration tests."},
        ]

    async def end_session(self, _agent_id):
        return None

    monkeypatch.setattr(BeyondPresenceProvider, "create_session", create_session)
    monkeypatch.setattr(BeyondPresenceProvider, "get_latest_conversation", latest_conversation)
    monkeypatch.setattr(BeyondPresenceProvider, "get_conversation_messages", conversation_messages)
    monkeypatch.setattr(BeyondPresenceProvider, "end_session", end_session)
    monkeypatch.setattr(
        transcript_service,
        "evaluate_answer",
        lambda question, _answer: {
            "question_id": question["id"],
            "score": 4,
            "max_score": 5,
            "communication_score": 4,
            "evidence": "Specific response.",
            "strengths": ["Provided an example"],
            "improvements": [],
            "not_assessed": False,
            "evaluation_source": "groq",
        },
    )
    created_session = client.post(
        "/api/v1/video/sessions",
        json={"candidate_id": candidate["id"], "interview_id": interview["id"]},
        headers=headers,
    )
    assert created_session.status_code == 200
    assert created_session.json()["url"] == f"https://bey.chat/{agent_id}"

    report = client.post(f"/api/v1/interviews/{interview['id']}/complete", headers=headers)

    assert report.status_code == 200
    assert report.json()["completion_status"] == "incomplete"
    assert report.json()["questions_answered"] == 2
    assert [item["answer"] for item in report.json()["question_feedback"]] == [
        "I solved a production issue by adding monitoring.\n\nThe team detected errors sooner.",
        "I use unit tests and integration tests.",
    ]
    assert client.delete(
        f"/api/v1/candidates/{candidate['id']}",
        headers=headers,
    ).status_code == 204


def test_text_interview_generates_more_questions_until_time_limit(monkeypatch):
    import app.api.v1.answers as answers_api
    import app.api.v1.interviews as interviews_api
    import app.services.interview_engine as interview_engine

    planned_questions = [
        {"category": "behavioral", "competency": "communication", "difficulty": "medium",
         "question": f"Question {index}?", "evaluation_criteria": ["Clear response"]}
        for index in range(1, 6)
    ]
    monkeypatch.setattr(interviews_api, "make_plan", lambda *_args: planned_questions)
    monkeypatch.setattr(
        interview_engine,
        "make_next_question",
        lambda *_args: {
            "category": "role_specific",
            "competency": "problem_solving",
            "difficulty": "medium",
            "question": "How would you investigate an intermittent production failure?",
            "evaluation_criteria": ["Clear investigation steps"],
        },
    )
    monkeypatch.setattr(answers_api, "decide_follow_up", lambda *_args: None)
    monkeypatch.setattr(
        answers_api,
        "evaluate_answer",
        lambda question, _answer: {
            "question_id": question["id"],
            "score": 4,
            "max_score": 5,
            "communication_score": 4,
            "evidence": "Explained the approach.",
            "strengths": ["Clear reasoning"],
            "improvements": [],
            "not_assessed": False,
        },
    )
    candidate = client.post(
        "/api/v1/candidates",
        json={"display_name": "Timed Interview Candidate", "privacy_acknowledged": True},
    ).json()
    headers = {"X-Session-Token": candidate["session_token"]}
    interview = client.post(
        "/api/v1/interviews",
        json={
            "candidate_id": candidate["id"],
            "target_role": "Engineer",
            "mode": "text",
            "question_count": 5,
            "time_limit_minutes": 15,
        },
        headers=headers,
    ).json()
    assert interview["remaining_seconds"] > 0

    for index in range(5):
        response = client.post(
            f"/api/v1/interviews/{interview['id']}/answers",
            json={"answer_text": f"A detailed answer to question {index + 1}."},
            headers=headers,
        )
        assert response.status_code == 200
        interview = response.json()["interview"]

    assert interview["question_count"] == 6
    assert interview["current_question"]["question"] == (
        "How would you investigate an intermittent production failure?"
    )
    assert client.delete(
        f"/api/v1/candidates/{candidate['id']}",
        headers=headers,
    ).status_code == 204


def test_expired_interview_rejects_answers_and_creates_partial_report(monkeypatch):
    from datetime import datetime, timedelta
    from app.db.database import SessionLocal
    from app.models.entities import Interview
    import app.api.v1.interviews as interviews_api

    monkeypatch.setattr(
        interviews_api,
        "make_plan",
        lambda *_args: [
            {"category": "behavioral", "competency": "communication", "difficulty": "medium",
             "question": f"Question {index}?", "evaluation_criteria": ["Clear response"]}
            for index in range(1, 6)
        ],
    )
    candidate = client.post(
        "/api/v1/candidates",
        json={"display_name": "Expired Interview Candidate", "privacy_acknowledged": True},
    ).json()
    headers = {"X-Session-Token": candidate["session_token"]}
    interview = client.post(
        "/api/v1/interviews",
        json={
            "candidate_id": candidate["id"],
            "target_role": "Engineer",
            "mode": "text",
            "question_count": 5,
            "time_limit_minutes": 15,
        },
        headers=headers,
    ).json()

    db = SessionLocal()
    try:
        stored = db.get(Interview, interview["id"])
        stored.started_at = datetime.utcnow() - timedelta(minutes=16)
        db.commit()
    finally:
        db.close()

    status = client.get(f"/api/v1/interviews/{interview['id']}", headers=headers)
    assert status.json()["remaining_seconds"] == 0
    assert status.json()["current_question"] is None
    rejected = client.post(
        f"/api/v1/interviews/{interview['id']}/answers",
        json={"answer_text": "This answer arrives after the deadline."},
        headers=headers,
    )
    assert rejected.status_code == 409

    report = client.post(f"/api/v1/interviews/{interview['id']}/complete", headers=headers)
    assert report.status_code == 200
    assert report.json()["completion_status"] == "incomplete"
    assert client.delete(
        f"/api/v1/candidates/{candidate['id']}",
        headers=headers,
    ).status_code == 204


def test_pause_and_resume_preserve_the_remaining_time(monkeypatch):
    import app.api.v1.interviews as interviews_api

    monkeypatch.setattr(
        interviews_api,
        "make_plan",
        lambda *_args: [
            {"category": "behavioral", "competency": "communication", "difficulty": "medium",
             "question": f"Question {index}?", "evaluation_criteria": ["Clear response"]}
            for index in range(1, 6)
        ],
    )
    candidate = client.post(
        "/api/v1/candidates",
        json={"display_name": "Paused Interview Candidate", "privacy_acknowledged": True},
    ).json()
    headers = {"X-Session-Token": candidate["session_token"]}
    interview = client.post(
        "/api/v1/interviews",
        json={
            "candidate_id": candidate["id"],
            "target_role": "Engineer",
            "mode": "text",
            "question_count": 5,
            "time_limit_minutes": 15,
        },
        headers=headers,
    ).json()
    path = f"/api/v1/interviews/{interview['id']}"

    paused = client.post(f"{path}/pause", headers=headers).json()
    repeated_pause = client.post(f"{path}/pause", headers=headers).json()
    assert paused["status"] == "paused"
    assert repeated_pause["paused_at"] == paused["paused_at"]
    resumed = client.post(f"{path}/resume", headers=headers).json()
    assert resumed["status"] == "in_progress"
    assert resumed["remaining_seconds"] > 0
    assert client.delete(
        f"/api/v1/candidates/{candidate['id']}",
        headers=headers,
    ).status_code == 204


def test_priya_demo_chat_is_available_without_an_account(monkeypatch):
    import app.api.v1.assistant as assistant_api

    class FakeGroqProvider:
        def complete_chat(self, messages):
            assert messages[0]["role"] == "system"
            assert "Priya" in messages[0]["content"]
            assert messages[-1] == {"role": "user", "content": "Help me introduce myself"}
            return "Of course! Start with your degree, key skills, and one relevant project."

    monkeypatch.setattr(assistant_api, "GroqProvider", FakeGroqProvider)
    response = client.post(
        "/api/v1/assistant/demo-chat",
        json={"message": "Help me introduce myself", "history": []},
    )
    assert response.status_code == 200
    assert "Start with your degree" in response.json()["message"]


def test_public_priya_demo_chat_route_is_registered(monkeypatch):
    from app.providers.groq_provider import GroqProvider

    monkeypatch.setattr(GroqProvider, "complete_chat", lambda self, _messages: "Let's practise your introduction.")
    response = client.post(
        "/api/v1/assistant/demo-chat",
        json={"message": "How do I prepare for a technical interview?", "history": []},
    )
    assert response.status_code == 200
    assert response.json()["message"] == "Let's practise your introduction."
