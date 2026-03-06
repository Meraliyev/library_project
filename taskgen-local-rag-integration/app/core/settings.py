from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DB_URL: str = "postgresql+psycopg2://taskgen:taskgen@localhost:5432/taskgen"
    REDIS_URL: str = "redis://localhost:6379/0"

    DEFAULT_PROVIDER: str = "openai"
    DEFAULT_LANGUAGE: str = "kk"
    ELO_K: float = 0.2

    RAG_API_BASE_URL: str = "http://localhost:8000"
    RAG_TOP_K: int = 3
    RAG_TIMEOUT: int = 90

    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4.1-mini"
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"

    ANTHROPIC_API_KEY: str = ""
    ANTHROPIC_MODEL: str = "claude-3-5-sonnet-20241022"
    ANTHROPIC_BASE_URL: str = "https://api.anthropic.com"

    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.0-flash"
    GEMINI_BASE_URL: str = "https://generativelanguage.googleapis.com/v1beta"

    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "gemma2:9b"

    LOG_LEVEL: str = "INFO"
    TEMPLATE_VERSION: str = "v1"


settings = Settings()
