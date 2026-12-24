from app.services.interview_planner import _fallback_questions, make_next_question


def test_fallback_question_generation_does_not_repeat(monkeypatch):
    import app.services.interview_planner as planner

    monkeypatch.setattr(planner, "GroqProvider", lambda: type("NoProvider", (), {"client": None})())
    questions = [
        {"question": item["question"], "answer": "A previous answer"}
        for item in _fallback_questions("Engineer", None)
    ]

    first = make_next_question("Engineer", None, "entry_level", questions)
    second = make_next_question(
        "Engineer",
        None,
        "entry_level",
        questions + [{"question": first["question"], "answer": "Another answer"}],
    )

    assert first["question"] not in [item["question"] for item in questions]
    assert second["question"] != first["question"]
