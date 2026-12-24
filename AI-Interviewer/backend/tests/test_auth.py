import uuid

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_google_sign_in_requires_server_configuration_and_privacy_acknowledgment(monkeypatch):
    import app.api.v1.auth as auth_api

    monkeypatch.setattr(auth_api.settings, "google_client_id", "")
    monkeypatch.setattr(auth_api.settings, "google_client_secret", "")
    assert client.get("/api/v1/auth/providers").json()["google_enabled"] is False
    assert client.get(
        "/api/v1/auth/google/start",
        params={"privacy_acknowledged": "true"},
    ).status_code == 503

    monkeypatch.setattr(auth_api.settings, "google_client_id", "client-id")
    monkeypatch.setattr(auth_api.settings, "google_client_secret", "client-secret")
    assert client.get("/api/v1/auth/google/start").status_code == 400
    response = client.get(
        "/api/v1/auth/google/start",
        params={"privacy_acknowledged": "true"},
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert "accounts.google.com" in response.headers["location"]
    assert "google_oauth_state" in response.cookies


def test_account_registration_login_and_private_interview_history(monkeypatch):
    import app.api.v1.interviews as interviews_api
    import app.api.v1.assistant as assistant_api

    email = f"{uuid.uuid4().hex}@example.com"
    monkeypatch.setattr(
        interviews_api,
        "make_plan",
        lambda *_args: [
            {
                "category": "behavioral",
                "competency": "communication",
                "difficulty": "medium",
                "question": f"Question {index}?",
                "evaluation_criteria": ["Clear response"],
            }
            for index in range(1, 6)
        ],
    )
    invalid_password_registration = client.post(
        "/api/v1/auth/register",
        json={
            "display_name": "Account Candidate",
            "email": email,
            "password": "a-strong-password-123",
            "privacy_acknowledged": True,
        },
    )
    assert invalid_password_registration.status_code == 422
    short_password_registration = client.post(
        "/api/v1/auth/register",
        json={
            "display_name": "Account Candidate",
            "email": email,
            "password": "Abc1234",
            "privacy_acknowledged": True,
        },
    )
    assert short_password_registration.status_code == 422

    registration = client.post(
        "/api/v1/auth/register",
        json={
            "display_name": "Account Candidate",
            "email": f" {email.upper()} ",
            "password": "Astrong1",
            "privacy_acknowledged": True,
        },
    )
    assert registration.status_code == 201
    account = registration.json()
    assert account["email"] == email
    assert "password" not in account
    assert client.post(
        "/api/v1/auth/register",
        json={
            "display_name": "Duplicate Candidate",
            "email": email,
            "password": "Another-strong-password",
            "privacy_acknowledged": True,
        },
    ).status_code == 409

    unknown_email_login = client.post(
        "/api/v1/auth/login",
        json={
            "email": f"{uuid.uuid4().hex}@example.com",
            "password": "A-strong-password-123",
        },
    )
    assert unknown_email_login.status_code == 401
    assert unknown_email_login.json()["detail"] == "User doesn't exist"

    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "wrong-password"},
    )
    assert bad_login.status_code == 401
    assert bad_login.json()["detail"] == "Invalid email or password"
    login = client.post(
        "/api/v1/auth/login",
        json={"email": email.upper(), "password": "Astrong1"},
    )
    assert login.status_code == 200
    active_account = login.json()
    headers = {"X-Session-Token": active_account["session_token"]}
    captured_messages = []
    monkeypatch.setattr(
        assistant_api.GroqProvider,
        "complete_chat",
        lambda _provider, messages: captured_messages.extend(messages) or "Let's practice one clear example.",
    )
    coach_chat = client.post(
        "/api/v1/assistant/chat",
        json={
            "candidate_id": active_account["id"],
            "message": "How can I make my answers clearer?",
            "history": [
                {"role": "user", "content": "I have an interview soon."},
                {"role": "assistant", "content": "What role are you preparing for?"},
            ],
        },
        headers=headers,
    )
    assert coach_chat.status_code == 200
    assert coach_chat.json()["message"] == "Let's practice one clear example."
    assert [message["role"] for message in captured_messages[-3:]] == [
        "user",
        "assistant",
        "user",
    ]
    assert client.post(
        "/api/v1/assistant/chat",
        json={"candidate_id": active_account["id"], "message": "Can you help?"},
    ).status_code == 404
    captured_messages = []
    monkeypatch.setattr(
        assistant_api.GroqProvider,
        "complete_chat",
        lambda _provider, messages: captured_messages.extend(messages) or "Let's practice one clear example.",
    )
    coach_chat = client.post(
        "/api/v1/assistant/chat",
        json={
            "candidate_id": active_account["id"],
            "message": "How can I make my answers clearer?",
            "history": [
                {"role": "user", "content": "I have an interview soon."},
                {"role": "assistant", "content": "What role are you preparing for?"},
            ],
        },
        headers=headers,
    )
    assert coach_chat.status_code == 200
    assert coach_chat.json()["message"] == "Let's practice one clear example."
    assert [message["role"] for message in captured_messages[-3:]] == [
        "user",
        "assistant",
        "user",
    ]
    assert client.post(
        "/api/v1/assistant/chat",
        json={"candidate_id": active_account["id"], "message": "Can you help?"},
    ).status_code == 404
    assert client.get(
        f"/api/v1/auth/me/{active_account['id']}",
        headers=headers,
    ).json()["email"] == email

    interview = client.post(
        "/api/v1/interviews",
        json={
            "candidate_id": active_account["id"],
            "target_role": "Software Engineer",
            "mode": "text",
        },
        headers=headers,
    )
    assert interview.status_code == 201
    history_path = f"/api/v1/candidates/{active_account['id']}/interviews"
    assert client.get(history_path).status_code == 404
    history = client.get(history_path, headers=headers)
    assert history.status_code == 200
    assert history.json()[0]["target_role"] == "Software Engineer"

    assert client.post(
        f"/api/v1/auth/logout/{active_account['id']}",
        headers=headers,
    ).status_code == 204
    assert client.get(
        f"/api/v1/auth/me/{active_account['id']}",
        headers=headers,
    ).status_code == 404
    refreshed_login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "Astrong1"},
    ).json()
    assert client.delete(
        f"/api/v1/candidates/{active_account['id']}",
        headers={"X-Session-Token": refreshed_login["session_token"]},
    ).status_code == 204


def test_registration_can_attach_to_an_existing_anonymous_candidate(monkeypatch):
    import app.api.v1.interviews as interviews_api

    monkeypatch.setattr(
        interviews_api,
        "make_plan",
        lambda *_args: [
            {
                "category": "behavioral",
                "competency": "communication",
                "difficulty": "medium",
                "question": f"Question {index}?",
                "evaluation_criteria": ["Clear response"],
            }
            for index in range(1, 6)
        ],
    )
    anonymous_candidate = client.post(
        "/api/v1/candidates",
        json={"display_name": "Existing Candidate", "privacy_acknowledged": True},
    ).json()
    legacy_headers = {"X-Session-Token": anonymous_candidate["session_token"]}
    anonymous_profile = client.get(
        f"/api/v1/auth/me/{anonymous_candidate['id']}",
        headers=legacy_headers,
    )
    assert anonymous_profile.status_code == 200
    assert anonymous_profile.json()["email"] is None
    interview = client.post(
        "/api/v1/interviews",
        json={
            "candidate_id": anonymous_candidate["id"],
            "target_role": "Designer",
            "mode": "text",
        },
        headers=legacy_headers,
    ).json()
    email = f"{uuid.uuid4().hex}@example.com"
    registration = client.post(
        "/api/v1/auth/register",
        json={
            "display_name": "Existing Candidate",
            "email": email,
            "password": "Another-strong-password",
            "privacy_acknowledged": True,
            "legacy_candidate_id": anonymous_candidate["id"],
        },
        headers=legacy_headers,
    )
    assert registration.status_code == 201
    account = registration.json()
    assert account["id"] == anonymous_candidate["id"]
    history = client.get(
        f"/api/v1/candidates/{account['id']}/interviews",
        headers={"X-Session-Token": account["session_token"]},
    )
    assert history.status_code == 200
    assert history.json()[0]["id"] == interview["id"]
    assert client.delete(
        f"/api/v1/candidates/{account['id']}",
        headers={"X-Session-Token": account["session_token"]},
    ).status_code == 204
