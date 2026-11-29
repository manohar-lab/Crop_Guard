"""Configuration settings for CropGuard."""

import os
from functools import lru_cache
from typing import List
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseModel):
    """Application settings loaded from environment variables."""

    telegram_bot_token: str = Field(default_factory=lambda: os.getenv("TELEGRAM_BOT_TOKEN", ""))
    anthropic_api_key: str = Field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY", ""))
    claude_model: str = Field(default_factory=lambda: os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5"))
    database_url: str = Field(
        default_factory=lambda: os.getenv("DATABASE_URL", "sqlite+aiosqlite:///crop_guard.db")
    )
    env: str = Field(default_factory=lambda: os.getenv("ENV", "development").lower())
    admin_ids: List[int] = Field(default_factory=list)
    max_diagnoses_per_hour: int = 10

    def __init__(self, **data):
        super().__init__(**data)
        admin_raw = os.getenv("ADMIN_IDS", "")
        if admin_raw and not self.admin_ids:
            parsed = []
            for item in admin_raw.split(","):
                item = item.strip()
                if item.isdigit():
                    parsed.append(int(item))
            self.admin_ids = parsed

    @property
    def is_production(self) -> bool:
        """Check if environment is production."""
        return self.env == "production"

    @property
    def async_database_url(self) -> str:
        """Ensure database URL is async compatible."""
        url = self.database_url
        if url.startswith("sqlite:///"):
            return url.replace("sqlite:///", "sqlite+aiosqlite:///")
        if url.startswith("postgresql://"):
            return url.replace("postgresql://", "postgresql+asyncpg://")
        return url


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
