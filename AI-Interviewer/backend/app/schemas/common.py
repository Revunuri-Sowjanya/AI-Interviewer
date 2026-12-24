from pydantic import BaseModel, Field, field_validator


class CandidateCreate(BaseModel):
    display_name: str = Field(min_length=1, max_length=100)
    privacy_acknowledged: bool = False
    
    @field_validator("display_name")
    @classmethod
    def trim_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Display name is required")
        return value


class CandidateResponse(BaseModel):
    id: str
    display_name: str
    session_token: str


class ResumeProfile(BaseModel):
    skills: list[str] = []
    education: list[str] = []
    projects: list[str] = []
    experience: list[str] = []
    internships: list[str] = []
    certifications: list[str] = []


class AnswerCreate(BaseModel):
    answer_text: str = Field(min_length=1, max_length=10000)

    @field_validator("answer_text")
    @classmethod
    def trim_answer(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Answer text is required")
        return value


class InterviewPlanQuestion(BaseModel):
    id: str
    category: str
    competency: str
    difficulty: str
    question: str
    evaluation_criteria: list[str]


class InterviewPlan(BaseModel):
    role: str = ""
    questions: list[InterviewPlanQuestion] = Field(min_length=1, max_length=12)


class AnswerEvaluation(BaseModel):
    question_id: str
    score: int = Field(ge=1, le=5)
    max_score: int = 5
    communication_score: int = Field(ge=1, le=5)
    evidence: str = Field(max_length=1000)
    strengths: list[str] = []
    improvements: list[str] = []
    not_assessed: bool = False


class FollowUpDecision(BaseModel):
    should_follow_up: bool
    question: str = Field(max_length=500)
    reason: str = Field(max_length=500)
