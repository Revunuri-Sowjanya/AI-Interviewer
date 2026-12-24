from sqlalchemy.orm import Session
from app.models.entities import Interview, InterviewAnswer, InterviewQuestion
from app.services.interview_planner import make_next_question
from app.services.interview_timing import remaining_seconds
import json


def active_question(db: Session, interview_id: str) -> InterviewQuestion | None:
    interview = db.get(Interview, interview_id)
    if not interview:
        return None
    from app.models.entities import InterviewAnswer
    for question in sorted(interview.questions, key=lambda q: q.sequence_number):
        answer = db.query(InterviewAnswer).filter_by(question_id=question.id).first()
        if not answer:
            return question
        if answer.evaluation_status == "error":
            return question
        if answer.follow_up_text and not answer.follow_up_answered:
            return question
    unanswered = []
    return sorted(unanswered, key=lambda q: q.sequence_number)[0] if unanswered else None


def ensure_next_question(db: Session, interview: Interview) -> None:
    if interview.mode != "text" or interview.status != "in_progress" or remaining_seconds(interview) <= 0:
        return
    if active_question(db, interview.id):
        return

    questions = sorted(interview.questions, key=lambda question: question.sequence_number)
    history = []
    for question in questions:
        answer = db.query(InterviewAnswer).filter_by(question_id=question.id).first()
        if answer and answer.evaluation_status == "evaluated":
            history.append({
                "question": question.question_text,
                "answer": answer.answer_text,
                "category": question.category,
                "competency": question.competency,
            })

    next_question = make_next_question(
        interview.target_role,
        _resume_profile(db, interview),
        interview.experience_level,
        history,
    )
    if remaining_seconds(interview) <= 0:
        return

    sequence_number = len(questions) + 1
    interview.questions.append(InterviewQuestion(
        sequence_number=sequence_number,
        category=next_question["category"],
        competency=next_question["competency"],
        difficulty=next_question["difficulty"],
        question_text=next_question["question"],
        evaluation_criteria_json=json.dumps(next_question["evaluation_criteria"]),
    ))
    interview.question_count = sequence_number
    db.commit()


def _resume_profile(db: Session, interview: Interview):
    from app.models.entities import Resume
    from app.schemas.common import ResumeProfile

    resume = db.get(Resume, interview.resume_id) if interview.resume_id else None
    if resume and resume.parsed_profile_json:
        return ResumeProfile.model_validate_json(resume.parsed_profile_json)
    return None
