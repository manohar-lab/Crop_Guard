"""Tests for database models and async session operations."""

import pytest
import pytest_asyncio
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from crop_guard.db.models import Base, User, Diagnosis, Feedback
from crop_guard.db.session import init_db


@pytest_asyncio.fixture
async def async_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    await init_db(engine)
    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        yield session
    await engine.dispose()


@pytest.mark.asyncio
async def test_create_user_and_diagnosis_and_feedback(async_session: AsyncSession):
    user = User(telegram_id=987654321, language="hi")
    async_session.add(user)
    await async_session.commit()

    retrieved_user = await async_session.get(User, 987654321)
    assert retrieved_user is not None
    assert retrieved_user.language == "hi"

    diag = Diagnosis(
        user_id=user.telegram_id,
        image_hash="abc123hash",
        description="Tomato leaves with brown spots",
        crop="tomato",
        top_diagnosis="Early Blight",
        confidence=0.88,
        raw_json='{"status": "ok"}',
        model_version="claude-sonnet-5-5",
        latency_ms=1240,
    )
    async_session.add(diag)
    await async_session.commit()

    assert diag.id is not None

    fb = Feedback(
        diagnosis_id=diag.id,
        rating="helpful",
        comment="Great advice",
        correct_label=None,
    )
    async_session.add(fb)
    await async_session.commit()

    res = await async_session.execute(select(Feedback).where(Feedback.diagnosis_id == diag.id))
    retrieved_fb = res.scalar_one_or_none()
    assert retrieved_fb is not None
    assert retrieved_fb.rating == "helpful"
