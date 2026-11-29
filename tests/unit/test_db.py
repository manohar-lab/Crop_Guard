"""Tests for database models and session operations."""

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from crop_guard.db.models import Diagnosis, Feedback, User
from crop_guard.db.session import init_db


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:", echo=False)
    init_db(engine)
    session_factory = sessionmaker(bind=engine, class_=Session, expire_on_commit=False)
    with session_factory() as session:
        yield session
    engine.dispose()


def test_create_user_and_diagnosis_and_feedback(db_session: Session):
    user = User(telegram_id=987654321, language="hi")
    db_session.add(user)
    db_session.commit()

    retrieved_user = db_session.get(User, 987654321)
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
    db_session.add(diag)
    db_session.commit()

    assert diag.id is not None

    fb = Feedback(
        diagnosis_id=diag.id,
        rating="helpful",
        comment="Great advice",
        correct_label=None,
    )
    db_session.add(fb)
    db_session.commit()

    res = db_session.execute(select(Feedback).where(Feedback.diagnosis_id == diag.id))
    retrieved_fb = res.scalar_one_or_none()
    assert retrieved_fb is not None
    assert retrieved_fb.rating == "helpful"
