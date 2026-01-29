from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/agent_evaluation"
    database_url_sync: str = "postgresql://postgres:postgres@localhost:5432/agent_evaluation"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Transcription
    transcription_enabled: bool = True
    whisper_model: str = "small"
    whisper_device: str = "cpu"
    default_first_speaker: str = "agent"
    stereo_agent_channel: str = "left"
    hf_token: str = ""  # HuggingFace token for speaker diarization

    # Ollama
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1:8b"

    # File Storage
    upload_dir: str = "./uploads"
    max_file_size_mb: int = 50

    # App
    debug: bool = True
    secret_key: str = "your-secret-key-change-in-production"
    access_token_expire_minutes: int = 60

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    return Settings()
