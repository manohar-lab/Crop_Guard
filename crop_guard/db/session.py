"""Database session and connection management supporting both sync and async operations."""

from collections.abc import AsyncGenerator, Generator
from contextlib import asynccontextmanager, contextmanager

from sqlalchemy import Engine, create_engine
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import Session, sessionmaker

from crop_guard.config import get_settings
from crop_guard.db.models import Base

_sync_engine: Engine | None = None
_sync_sessionmaker: sessionmaker[Session] | None = None

_async_engine: AsyncEngine | None = None
_async_sessionmaker: async_sessionmaker[AsyncSession] | None = None


def get_engine() -> Engine:
    """Get or create singleton synchronous Engine."""
    global _sync_engine
    if _sync_engine is None:
        settings = get_settings()
        url = settings.database_url
        if url.startswith("sqlite+aiosqlite:///"):
            url = url.replace("sqlite+aiosqlite:///", "sqlite:///")
        elif url.startswith("postgresql+asyncpg:///"):
            url = url.replace("postgresql+asyncpg:///", "postgresql:///")
        connect_args = {}
        if "sqlite" in url:
            connect_args["check_same_thread"] = False
        _sync_engine = create_engine(url, echo=False, connect_args=connect_args)
    return _sync_engine


def get_sessionmaker() -> sessionmaker[Session]:
    """Get or create synchronous sessionmaker."""
    global _sync_sessionmaker
    if _sync_sessionmaker is None:
        engine = get_engine()
        _sync_sessionmaker = sessionmaker(
            bind=engine,
            class_=Session,
            expire_on_commit=False,
            autoflush=False,
        )
    return _sync_sessionmaker


def SessionLocal() -> Session:
    """Convenience alias to create a new synchronous Session."""
    return get_sessionmaker()()


def init_db(engine: Engine | None = None) -> None:
    """Initialize database tables synchronously."""
    target_engine = engine or get_engine()
    Base.metadata.create_all(bind=target_engine)


@contextmanager
def get_db() -> Generator[Session, None, None]:
    """Provide a transactional synchronous session."""
    session_factory = get_sessionmaker()
    session = session_factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


# Async support for environments configured with async drivers
def get_async_engine() -> AsyncEngine:
    """Get or create singleton AsyncEngine."""
    global _async_engine
    if _async_engine is None:
        settings = get_settings()
        url = settings.async_database_url
        connect_args = {}
        if "sqlite" in url:
            connect_args["check_same_thread"] = False
        _async_engine = create_async_engine(
            url,
            echo=False,
            future=True,
            connect_args=connect_args,
        )
    return _async_engine


def get_async_sessionmaker() -> async_sessionmaker[AsyncSession]:
    """Get or create async sessionmaker."""
    global _async_sessionmaker
    if _async_sessionmaker is None:
        engine = get_async_engine()
        _async_sessionmaker = async_sessionmaker(
            bind=engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
        )
    return _async_sessionmaker


def AsyncSessionLocal() -> AsyncSession:
    """Convenience alias to create a new AsyncSession."""
    return get_async_sessionmaker()()


@asynccontextmanager
async def get_async_db() -> AsyncGenerator[AsyncSession, None]:
    """Provide a transactional async session."""
    session_factory = get_async_sessionmaker()
    async with session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
