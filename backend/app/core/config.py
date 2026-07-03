from pydantic_settings import BaseSettings
from pydantic import field_validator
from typing import Optional


class Settings(BaseSettings):
    APP_NAME: str = "MVP Learning Platform"
    DEBUG: bool = True

    DATABASE_URL: str = "postgresql+psycopg2://mvp_user:mvp_pass@localhost:5432/mvp_db"
    QWEN_API_KEY: Optional[str] = None
    QWEN_MODEL: str = "qwen-max"
    GITHUB_TOKEN: Optional[str] = None
    JWT_SECRET: str
    CORS_ORIGINS: str = "http://localhost:3000"
    RATE_LIMIT_SEARCH: str = "10/minute"
    RATE_LIMIT_LEARNING_PATH: str = "5/minute"
    RATE_LIMIT_AUTH: str = "20/minute"

    @field_validator("JWT_SECRET")
    @classmethod
    def validate_jwt_secret(cls, v: str) -> str:
        if not v or v == "change-this-secret-in-production":
            raise ValueError(
                "JWT_SECRET 必须设置为一个安全的随机值，"
                "禁止使用默认值 'change-this-secret-in-production'"
            )
        return v

    class Config:
        env_file = ".env"


settings = Settings()
