from collections import defaultdict
from app.models.entities import InterviewAnswer, InterviewQuestion
from app.services.evaluation_service import WEIGHTS
import json


def build_report(db, interview) -> dict:
    by_category = defaultdict(list)
    strengths = []
    improvements = []
    recommendations = []
    question_feedback = []
    rubric_categories = {
        "role_technical": "role_technical",
        "problem_solving": "problem_solving",
        "resume_project": "resume_project",
        "behavioral": "behavioral",
    }
    for question in sorted(interview.questions, key=lambda q: q.sequence_number):
        answer = db.query(InterviewAnswer).filter_by(question_id=question.id).first()
        if not answer or not answer.evaluation_json:
            continue
        evaluation = json.loads(answer.evaluation_json)
        if not evaluation.get("not_assessed"):
            rubric_category = rubric_categories.get(question.category)
            if rubric_category:
                by_category[rubric_category].append(evaluation["score"])
            if evaluation.get("communication_score") is not None:
                by_category["communication"].append(evaluation["communication_score"])
        strengths.extend(evaluation.get("strengths", [])[:2])
        improvements.extend(evaluation.get("improvements", [])[:2])
        recommendations.append({
            "question_number": question.sequence_number,
            "suggested_framework": f"Answer with 2-3 specific points for: {question.question_text}",
        })
        question_feedback.append({
            "question_id": question.id,
            "question": question.question_text,
            "answer": answer.answer_text,
            "score": None if evaluation.get("not_assessed") else evaluation["score"],
            "evaluation_source": evaluation.get("evaluation_source", "groq"),
            "evidence": evaluation.get("evidence", ""),
            "strengths": evaluation.get("strengths", []),
            "improvements": evaluation.get("improvements", []),
        })

    category_scores = {}
    for category in ("role_technical", "communication", "problem_solving", "resume_project", "behavioral"):
        values = by_category.get(category)
        category_scores[category] = {
            "score": round(sum(values) / len(values), 2) if values else None,
            "status": "assessed" if values else "not_assessed",
            "weight": WEIGHTS[category],
        }
    assessed = {category: data["score"] for category, data in category_scores.items() if data["score"] is not None}
    assessed_weight = sum(category_scores[category]["weight"] for category in assessed)
    overall = (
        round(sum((score / 5.0) * category_scores[category]["weight"] for category, score in assessed.items()) * 100 / assessed_weight)
        if assessed_weight else None
    )
    return {
        "overall_score": overall,
        "category_scores": category_scores,
        "strengths": list(dict.fromkeys(strengths))[:6],
        "improvements": list(dict.fromkeys(improvements))[:6],
        "recommendations": recommendations,
        "question_feedback": question_feedback,
        "completion_status": interview.status,
        "questions_answered": sum(1 for q in interview.questions if db.query(InterviewAnswer).filter_by(question_id=q.id).first()),
    }
