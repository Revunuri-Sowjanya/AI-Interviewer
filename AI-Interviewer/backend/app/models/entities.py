import uuid
from datetime import datetime
from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.database import Base


def uuid_value() -> str:
    return str(uuid.uuid4())


class Candidate(Base):
    __tablename__ = "candidates"
    __table_args__ = (Index("uq_candidates_email", "email", unique=True),)
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uuid_value)
    display_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str | None] = mapped_column(String(254), nullable=True)
    password_hash: Mapped[str | None] = mapped_column(String(256), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    privacy_acknowledged: Mapped[bool] = mapped_column(Boolean, default=False)
    session_token_hash: Mapped[str] = mapped_column(String(64), nullable=False, default="")
    resumes: Mapped[list["Resume"]] = relationship(back_populates="candidate")


class Resume(Base):
    __tablename__ = "resumes"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uuid_value)
    candidate_id: Mapped[str] = mapped_column(ForeignKey("candidates.id"))
    original_filename: Mapped[str] = mapped_column(String(255))
    storage_key: Mapped[str] = mapped_column(String(255))
    extracted_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    parsed_profile_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    parse_status: Mapped[str] = mapped_column(String(30), default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    candidate: Mapped["Candidate"] = relationship(back_populates="resumes")


class Interview(Base):
    __tablename__ = "interviews"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uuid_value)
    candidate_id: Mapped[str] = mapped_column(ForeignKey("candidates.id"))
    resume_id: Mapped[str | None] = mapped_column(String, nullable=True)
    target_role: Mapped[str] = mapped_column(String(200))
    experience_level: Mapped[str] = mapped_column(String(30), default="entry_level")
    mode: Mapped[str] = mapped_column(String(20), default="text")
    question_count: Mapped[int] = mapped_column(Integer, default=5)
    time_limit_minutes: Mapped[int] = mapped_column(Integer, default=15)
    paused_duration_seconds: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(20), default="created")
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    paused_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    follow_up_count: Mapped[int] = mapped_column(Integer, default=0)
    questions: Mapped[list["InterviewQuestion"]] = relationship(back_populates="interview")


class InterviewQuestion(Base):
    __tablename__ = "interview_questions"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uuid_value)
    interview_id: Mapped[str] = mapped_column(ForeignKey("interviews.id"))
    sequence_number: Mapped[int] = mapped_column(Integer)
    category: Mapped[str] = mapped_column(String(50))
    competency: Mapped[str] = mapped_column(String(100))
    difficulty: Mapped[str] = mapped_column(String(20))
    question_text: Mapped[str] = mapped_column(Text)
    evaluation_criteria_json: Mapped[str] = mapped_column(Text)
    interview: Mapped["Interview"] = relationship(back_populates="questions")


class InterviewAnswer(Base):
    __tablename__ = "interview_answers"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uuid_value)
    question_id: Mapped[str] = mapped_column(ForeignKey("interview_questions.id"))
    answer_text: Mapped[str] = mapped_column(Text)
    submitted_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    evaluation_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    evaluation_status: Mapped[str] = mapped_column(String(20), default="pending")
    follow_up_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    follow_up_answered: Mapped[bool] = mapped_column(Boolean, default=True)


class InterviewReport(Base):
    __tablename__ = "interview_reports"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uuid_value)
    interview_id: Mapped[str] = mapped_column(ForeignKey("interviews.id"), unique=True)
    overall_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    category_scores_json: Mapped[str] = mapped_column(Text)
    strengths_json: Mapped[str] = mapped_column(Text)
    improvements_json: Mapped[str] = mapped_column(Text)
    recommendations_json: Mapped[str] = mapped_column(Text)
    generated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ProviderSession(Base):
    __tablename__ = "provider_sessions"
    agent_id: Mapped[str] = mapped_column("provider_session_id", String, primary_key=True)
    candidate_id: Mapped[str] = mapped_column(ForeignKey("candidates.id"))
    interview_id: Mapped[str | None] = mapped_column(ForeignKey("interviews.id"), nullable=True)
    agent_url: Mapped[str] = mapped_column("room_name", String(255))
    conversation_id: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
