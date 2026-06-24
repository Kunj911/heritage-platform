import os
import sys
from pathlib import Path
from typing import Literal, Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

# Resolve the backend directory path dynamically to find the .env file
BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
ENV_PATH = BACKEND_DIR / ".env"

if ENV_PATH.exists():
    load_dotenv(dotenv_path=ENV_PATH)
else:
    load_dotenv()

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ENV_PATH) if ENV_PATH.exists() else ".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

    APP_NAME: str = "Heritage Preservation & Exploration Platform API"
    APP_ENV: Literal["development", "staging", "production"] = Field(default="development")
    SECRET_KEY: str = Field(min_length=32)
    DATABASE_URL: str = Field(...)
    REDIS_URL: str = Field(...)

    # CORS configuration (needed for production middleware)
    CORS_ORIGINS: str = Field(default="*")

    # Cloudflare R2 / S3 Storage Settings
    R2_ENDPOINT_URL: str = Field(default="https://fake-r2-endpoint.com")
    R2_ACCESS_KEY_ID: str = Field(default="r2_access_key_id")
    R2_SECRET_ACCESS_KEY: str = Field(default="r2_secret_access_key")
    R2_BUCKET_NAME: str = Field(default="heritage-media")

    # Token configuration
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30)
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7)
    TOKEN_REUSE_GRACE_SECONDS: int = Field(default=30)

    # Feature flags
    HARD_DELETE_ENABLED: bool = Field(default=False)
    MILESTONE_ENABLED: bool = Field(default=True)

    # File size limits in bytes
    MAX_IMAGE_SIZE: int = Field(default=10 * 1024 * 1024)      # 10 MB
    MAX_AUDIO_SIZE: int = Field(default=50 * 1024 * 1024)      # 50 MB
    MAX_VIDEO_SIZE: int = Field(default=250 * 1024 * 1024)    # 250 MB
    MAX_DOCUMENT_SIZE: int = Field(default=25 * 1024 * 1024)   # 25 MB
    MAX_MODEL_3D_SIZE: int = Field(default=100 * 1024 * 1024)  # 100 MB

    # SMTP configuration
    SMTP_HOST: Optional[str] = Field(default=None)
    SMTP_PORT: int = Field(default=587)
    SMTP_USER: Optional[str] = Field(default=None)
    SMTP_PASSWORD: Optional[str] = Field(default=None)
    FROM_EMAIL: str = Field(default="no-reply@fittree.org")

    @field_validator("DATABASE_URL")
    @classmethod
    def validate_database_url(cls, v: str) -> str:
        if v.startswith("sqlite://"):
            return v.replace("sqlite://", "sqlite+aiosqlite://", 1)
        if v.startswith("sqlite+aiosqlite://"):
            return v
        if not v.startswith("postgresql+asyncpg://"):
            # Auto-translate standard postgres urls for async driver
            if v.startswith("postgresql://"):
                return v.replace("postgresql://", "postgresql+asyncpg://", 1)
            raise ValueError("DATABASE_URL must be a valid postgresql or sqlite connection string")
        return v

    @field_validator("REDIS_URL")
    @classmethod
    def validate_redis_url(cls, v: str) -> str:
        if not (v.startswith("redis://") or v.startswith("rediss://")):
            raise ValueError("REDIS_URL must start with redis:// or rediss://")
        return v

try:
    settings = Settings()
except Exception as e:
    print("=" * 80, file=sys.stderr)
    print("CRITICAL CONFIGURATION ERROR: Environment initialization failed!", file=sys.stderr)
    print(f"Error details: {e}", file=sys.stderr)
    print("-" * 80, file=sys.stderr)
    print("Please verify that your environment variables are configured correctly.", file=sys.stderr)
    print("You must have a .env file in the backend workspace directory (apps/backend/.env)", file=sys.stderr)
    print("or set the variables on your system environment.", file=sys.stderr)
    print("Required variables: SECRET_KEY (min 32 chars), DATABASE_URL, REDIS_URL.", file=sys.stderr)
    print("Refer to .env.example for templates and default values.", file=sys.stderr)
    print("=" * 80, file=sys.stderr)
    sys.exit(1)
