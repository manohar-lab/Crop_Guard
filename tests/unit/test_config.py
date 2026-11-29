"""Tests for configuration settings."""

import os
from crop_guard.config import Settings


def test_default_settings():
    settings = Settings()
    assert settings.claude_model == "claude-sonnet-5-5"
    assert settings.env == "development"
    assert not settings.is_production
    assert "sqlite" in settings.database_url


def test_admin_ids_parsing(monkeypatch):
    monkeypatch.setenv("ADMIN_IDS", "12345, 67890, invalid, 111")
    settings = Settings()
    assert settings.admin_ids == [12345, 67890, 111]


def test_async_database_url_conversion():
    settings = Settings(database_url="sqlite:///test.db")
    assert settings.async_database_url == "sqlite+aiosqlite:///test.db"

    pg_settings = Settings(database_url="postgresql://user:pass@localhost/db")
    assert pg_settings.async_database_url == "postgresql+asyncpg://user:pass@localhost/db"
