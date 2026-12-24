import json
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.database import Base
from app.models.entities import Candidate, Interview, InterviewAnswer, InterviewQuestion
from app.services.report_service import build_report


def make_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)()


def test_report_weighted_score_and_not_assessed_categories():
    db = make_session()
    candidate = Candidate(display_name="Report Test", privacy_acknowledged=True)
    db.add(candidate)
    db.flush()
    interview = Interview(candidate_id=candidate.id, target_role="Engineer", mode="text", question_count=5, status="completed")
    db.add(interview)
    db.flush()

    examples = [
        ("role_technical", 4, 3),
        ("problem_solving", 4, 3),
        ("resume_project", 4, 3),
        ("behavioral", 3, 3),
        ("candidate_topic", 4, 3),
    ]
    for index, (category, score, communication_score) in enumerate(examples, 1):
        question = InterviewQuestion(
            interview_id=interview.id,
            sequence_number=index,
            category=category,
            competency="competency",
            difficulty="medium",
            question_text=f"Question {index}",
            evaluation_criteria_json="[]",
        )
        db.add(question)
        db.flush()
        evaluation = {
            "score": score,
            "communication_score": communication_score,
            "not_assessed": False,
            "evidence": "Evidence",
            "strengths": [],
            "improvements": [],
        }
        db.add(InterviewAnswer(
            question_id=question.id,
            answer_text="Answer",
            evaluation_json=json.dumps(evaluation),
            evaluation_status="evaluated",
        ))

    db.commit()
    report = build_report(db, interview)
    assert report["overall_score"] == 74
    assert report["category_scores"]["communication"]["score"] == 3
    assert report["category_scores"]["communication"]["status"] == "assessed"
    assert [item["question_number"] for item in report["recommendations"]] == [1, 2, 3, 4, 5]
    db.close()
