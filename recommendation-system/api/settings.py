from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DB_URL: str = "postgresql+psycopg2://reco:reco@localhost:5432/reco"
    REDIS_URL: str = "redis://localhost:6379/0"

    TOP_N_DEFAULT: int = 50
    KK_SHARE_MIN_DEFAULT: float = 0.35
    MIN_GAP_DELTA_DEFAULT: float = 0.15

    LAMBDA_1: float = 1.0
    LAMBDA_2: float = 0.6
    LAMBDA_3: float = 0.5
    LAMBDA_4: float = 0.2
    LAMBDA_5: float = 0.3

    BANDIT_ALPHA: float = 1.0


settings = Settings()
