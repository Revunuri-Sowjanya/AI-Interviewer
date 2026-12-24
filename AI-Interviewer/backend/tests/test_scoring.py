import pytest
from app.providers.groq_provider import GroqProvider
from app.services.evaluation_service import calculate_weighted_score, evaluate_answer


def test_weighted_score_example():
    scores = {
        "role_technical": 4,
        "communication": 3,
        "problem_solving": 4,
        "resume_project": 4,
        "behavioral": 3,
    }
    assert calculate_weighted_score(scores) == 74


def test_missing_category_is_not_assessed():
    assert calculate_weighted_score({"role_technical": 5}) == 30


def test_answer_evaluation_uses_local_fallback_when_groq_fails(monkeypatch):
    def initialize_provider(provider):
        provider.client = object()

    def fail_evaluation(*_args, **_kwargs):
        raise RuntimeError("provider unavailable")

    monkeypatch.setattr(GroqProvider, "__init__", initialize_provider)
    monkeypatch.setattr(GroqProvider, "complete_validated", fail_evaluation)

    evaluation = evaluate_answer(
        {
            "id": "question-1",
            "question": "How did you solve the problem?",
            "evaluation_criteria": ["Explain your approach"],
        },
        "I used a clear step-by-step approach because I learned from the result.",
    )

    assert evaluation["evaluation_source"] == "local_fallback"
    assert evaluation["score"] >= 1


def test_answer_evaluation_requests_a_strict_json_schema(monkeypatch):
    captured = {}

    def initialize_provider(provider):
        provider.client = object()

    def evaluate_with_schema(_provider, system, user, validator, response_schema=None):
        captured["schema"] = response_schema
        return validator({
            "question_id": "question-1",
            "score": 4,
            "max_score": 5,
            "communication_score": 4,
            "evidence": "Clear debugging steps.",
            "strengths": ["Explained the approach"],
            "improvements": [],
            "not_assessed": False,
        })

    monkeypatch.setattr(GroqProvider, "__init__", initialize_provider)
    monkeypatch.setattr(GroqProvider, "complete_validated", evaluate_with_schema)

    evaluation = evaluate_answer(
        {
            "id": "question-1",
            "question": "How did you solve a defect?",
            "evaluation_criteria": ["Explain your approach"],
        },
        "I reproduced the defect and verified the fix.",
    )

    schema = captured["schema"]
    assert schema["properties"]["not_assessed"]["type"] == "boolean"
    assert schema["additionalProperties"] is False
    assert set(schema["required"]) == set(schema["properties"])
    assert evaluation["evaluation_source"] == "groq"


def test_groq_request_failure_is_not_retried_as_json_repair(monkeypatch):
    provider = object.__new__(GroqProvider)
    provider.client = object()
    calls = []

    def fail_request(system, user):
        calls.append((system, user))
        raise RuntimeError("provider unavailable")

    monkeypatch.setattr(provider, "_complete_text", fail_request)

    with pytest.raises(RuntimeError, match="provider unavailable"):
        provider.complete_validated("system", "user", lambda value: value)

    assert len(calls) == 1
