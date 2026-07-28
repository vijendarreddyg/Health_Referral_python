from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_version: str = "0.1.0"
    app_base_url: str = "http://localhost:8000"
    allowed_origins: str = "http://localhost:5173"

    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/dhrs"
    redis_url: str = "redis://localhost:6379/0"

    jwt_secret: str = Field(default="change-me-in-production")
    session_timeout_minutes: int = 30
    mobile_hash_salt: str = "default_salt"
    otp_validity_seconds: int = 300
    otp_rate_limit_per_hour: int = 3

    s3_endpoint: str | None = None
    s3_region: str = "ap-south-1"
    s3_bucket: str = "dhrs"
    s3_access_key: str | None = None
    s3_secret_key: str | None = None

    pdf_output_dir: str = "pdfs"
    emri_webhook_secret: str | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()

