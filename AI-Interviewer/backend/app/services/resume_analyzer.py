import re
from app.schemas.common import ResumeProfile
from app.providers.groq_provider import GroqProvider
from app.prompts.templates import EXTRACTION_PROMPT


SKILL_HINTS = ["python", "java", "javascript", "typescript", "react", "fastapi", "django", "sql",
               "postgresql", "mongodb", "docker", "kubernetes", "aws", "azure", "git", "html", "css",
               "machine learning", "networking", "hr", "recruiting"]


def analyze_resume(text: str) -> ResumeProfile:
    provider = GroqProvider()
    if provider.client:
        try:
            return provider.complete_validated(
                EXTRACTION_PROMPT,
                text[:12000],
                ResumeProfile.model_validate,
            )
        except Exception:
            pass
    lower = text.lower()
    skills = [hint.title() if hint not in ("sql", "hr") else hint.upper() for hint in SKILL_HINTS if hint in lower]
    lines = [line.strip(" \t-*•") for line in text.splitlines() if line.strip()]
    projects = [line[:180] for line in lines if re.search(r"project|built|developed|created", line, re.I)][:5]
    experience = [line[:180] for line in lines if re.search(r"experience|intern|engineer|developer|associate", line, re.I)][:5]
    education = [line[:180] for line in lines if re.search(r"bachelor|master|diploma|degree|university|college", line, re.I)][:5]
    certifications = [line[:180] for line in lines if re.search(r"certif|certificate", line, re.I)][:5]
    return ResumeProfile(skills=skills, education=education, projects=projects, experience=experience,
                         internships=experience, certifications=certifications)
