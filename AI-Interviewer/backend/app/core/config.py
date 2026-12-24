from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str = "sqlite:///./ai_interviewer.db"
    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-20b"
    beyond_presence_api_key: str = ""
    beyond_presence_avatar_id: str = ""
    beyond_presence_api_url: str = "https://api.bey.dev/v1"
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/api/v1/auth/google/callback"
    frontend_base_url: str = "http://localhost:5173"
    stt_provider: str = "groq"
    stt_model: str = "whisper-large-v3-turbo"
    tts_api_url: str = ""
    tts_api_key: str = ""
    tts_model: str = ""
    tts_voice: str = "alloy"
    max_resume_size_mb: int = 5
    session_retention_days: int = 30

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
PRIVATE_UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"
PRIVATE_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
