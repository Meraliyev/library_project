from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DB_URL: str = "postgresql+psycopg2://search:search@localhost:5432/search"
    REDIS_URL: str = "redis://localhost:6379/0"

    RAG_API_BASE_URL: str = "http://localhost:8000"
    RAG_TOP_K: int = 40
    RAG_TIMEOUT: int = 90

    LOG_LEVEL: str = "INFO"
    DEFAULT_SEARCH_TOP_K: int = 20
    ANN_WEIGHT: float = 0.55
    BM25_WEIGHT: float = 0.45
    RERANK_BONUS_TEXT: float = 0.15
    RERANK_BONUS_TOPIC: float = 0.10

    DEFAULT_USER_ROLE: str = "student"
    DEFAULT_USER_AGE: int = 20


settings = Settings()
