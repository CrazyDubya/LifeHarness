from pydantic_settings import BaseSettings
from pydantic import model_validator
from typing import List, Union, Any, Optional


DEV_SECRET_KEY = "dev-secret-key-change-in-production"


class Settings(BaseSettings):
    # Database. DATABASE_URL wins when set; otherwise, when POSTGRES_HOST is set,
    # the URL is built from the POSTGRES_* fields so a password with characters
    # such as @ or / is escaped correctly.
    DATABASE_URL: str = "sqlite:///./lifeharness.db"
    POSTGRES_HOST: Optional[str] = None
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "lifeharness"
    POSTGRES_PASSWORD: Optional[str] = None
    POSTGRES_DB: str = "lifeharness"

    # JWT
    SECRET_KEY: str = DEV_SECRET_KEY
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080  # 7 days

    # Token Broker (OpenAI-compatible cheap inference) — question generation
    TOKENBROKER_API_KEY: str = ""
    TOKENBROKER_API_BASE_URL: str = "https://api.thetokenbroker.ai/v1"
    TOKENBROKER_MODEL: str = "gemini-3.8-flash"

    # TypeSafe Jev (decision model) — candidate ranking
    TYPESAFE_API_KEY: str = ""
    TYPESAFE_API_BASE_URL: str = "https://api.typesafe.ai"
    JEV_MODEL: str = "jev-latest"
    JEV_CONFIDENCE_THRESHOLD: float = 0.55

    # Candidate pool
    CANDIDATE_POOL_CAP: int = 25
    CANDIDATES_PER_TOPUP: int = 4
    CANDIDATE_POOL_MIN: int = 5

    # Latency guards: bound the worst case, never the typical case.
    CANDIDATE_GEN_TIMEOUT_S: float = 12.0

    # CORS - stored as string in .env, converted to list
    CORS_ORIGINS: Union[str, List[str]] = "http://localhost:5173,http://localhost:3000"

    # Environment
    ENVIRONMENT: str = "development"
    
    # Sentry (optional - for error tracking)
    SENTRY_DSN: Optional[str] = None

    @model_validator(mode='before')
    @classmethod
    def parse_cors_origins(cls, values: Any) -> Any:
        if isinstance(values, dict):
            cors = values.get('CORS_ORIGINS')
            if isinstance(cors, str):
                values['CORS_ORIGINS'] = [origin.strip() for origin in cors.split(',')]
        return values

    @model_validator(mode='after')
    def build_database_url_from_parts(self):
        if "DATABASE_URL" not in self.model_fields_set and self.POSTGRES_HOST:
            from sqlalchemy.engine import URL

            self.DATABASE_URL = URL.create(
                drivername="postgresql",
                username=self.POSTGRES_USER,
                password=self.POSTGRES_PASSWORD,
                host=self.POSTGRES_HOST,
                port=self.POSTGRES_PORT,
                database=self.POSTGRES_DB,
            ).render_as_string(hide_password=False)
        return self

    @model_validator(mode='after')
    def refuse_dev_secret_in_production(self):
        if (
            self.ENVIRONMENT == "production"
            and self.SECRET_KEY == DEV_SECRET_KEY
        ):
            raise ValueError(
                "Refusing to start in production with the default dev SECRET_KEY. "
                "Set a unique SECRET_KEY in the environment."
            )
        return self

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
