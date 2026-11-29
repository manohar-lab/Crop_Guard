"""Unit tests for Stage 7 - Bot Handlers, Commands, and Rate Limiting."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from crop_guard.bot.handlers import (
    WAITING_FOR_CORRECTION,
    WAITING_FOR_PHOTO_OR_TEXT,
    correction_text_handler,
    delete_my_data_command,
    feedback_callback_handler,
    help_command,
    history_command,
    language_callback_handler,
    start_command,
    stats_command,
    voice_handler,
)
from crop_guard.config import get_settings
from crop_guard.db.models import Diagnosis, Feedback, User
from crop_guard.db.session import SessionLocal, init_db
from crop_guard.services.ratelimit import RateLimiter


@pytest.fixture(autouse=True)
def setup_test_db():
    init_db()
    # Clean users and records before each test
    with SessionLocal() as db:
        db.query(Feedback).delete()
        db.query(Diagnosis).delete()
        db.query(User).delete()
        db.commit()


def test_rate_limiter_allows_up_to_limit_and_blocks():
    limiter = RateLimiter(max_requests=3, window_seconds=60)
    user_id = 99999

    assert limiter.is_allowed(user_id) is True
    assert limiter.is_allowed(user_id) is True
    assert limiter.is_allowed(user_id) is True
    # 4th request exceeds limit of 3
    assert limiter.is_allowed(user_id) is False

    limiter.reset_for_user(user_id)
    assert limiter.is_allowed(user_id) is True


@pytest.mark.asyncio
async def test_start_command_creates_user_and_shows_keyboard():
    update = MagicMock()
    update.effective_user.id = 12345
    update.message.reply_html = AsyncMock()
    context = MagicMock()

    state = await start_command(update, context)

    assert state == WAITING_FOR_PHOTO_OR_TEXT
    update.message.reply_html.assert_called_once()

    # Check user created in DB
    with SessionLocal() as db:
        user = db.get(User, 12345)
        assert user is not None
        assert user.language == "en"


@pytest.mark.asyncio
async def test_language_callback_updates_language():
    # Pre-create user
    with SessionLocal() as db:
        db.add(User(telegram_id=23456, language="en"))
        db.commit()

    update = MagicMock()
    update.effective_user.id = 23456
    update.callback_query.data = "lang:hi"
    update.callback_query.answer = AsyncMock()
    update.callback_query.edit_message_text = AsyncMock()
    context = MagicMock()

    state = await language_callback_handler(update, context)
    assert state == WAITING_FOR_PHOTO_OR_TEXT

    # Check language updated
    with SessionLocal() as db:
        user = db.get(User, 23456)
        assert user.language == "hi"


@pytest.mark.asyncio
async def test_help_and_voice_handler():
    update = MagicMock()
    update.effective_user.id = 34567
    update.message.reply_html = AsyncMock()
    context = MagicMock()

    await help_command(update, context)
    assert update.message.reply_html.call_count == 1

    await voice_handler(update, context)
    assert update.message.reply_html.call_count == 2
    last_call_text = update.message.reply_html.call_args[0][0]
    assert "voice" in last_call_text.lower() or "वॉयस" in last_call_text or "voice" in last_call_text


@pytest.mark.asyncio
async def test_history_command():
    user_id = 45678
    with SessionLocal() as db:
        user = User(telegram_id=user_id, language="en")
        db.add(user)
        db.add(
            Diagnosis(
                user_id=user_id,
                image_hash="hash1",
                crop="Tomato",
                top_diagnosis="Early Blight",
                confidence=0.88,
            )
        )
        db.commit()

    update = MagicMock()
    update.effective_user.id = user_id
    update.message.reply_html = AsyncMock()
    context = MagicMock()

    await history_command(update, context)
    update.message.reply_html.assert_called_once()
    msg = update.message.reply_html.call_args[0][0]
    assert "Tomato" in msg
    assert "Early Blight" in msg


@pytest.mark.asyncio
async def test_delete_my_data_command():
    user_id = 56789
    with SessionLocal() as db:
        user = User(telegram_id=user_id, language="en")
        db.add(user)
        db.add(Diagnosis(user_id=user_id, image_hash="h1", crop="Rice"))
        db.commit()

    update = MagicMock()
    update.effective_user.id = user_id
    update.message.reply_html = AsyncMock()
    context = MagicMock()

    await delete_my_data_command(update, context)

    with SessionLocal() as db:
        user = db.get(User, user_id)
        assert user is None


@pytest.mark.asyncio
async def test_admin_stats_command():
    admin_id = 77777
    settings = get_settings()
    settings.admin_ids = [admin_id]

    update = MagicMock()
    update.effective_user.id = admin_id
    update.message.reply_html = AsyncMock()
    context = MagicMock()

    await stats_command(update, context)
    update.message.reply_html.assert_called_once()
    stats_text = update.message.reply_html.call_args[0][0]
    assert "CropGuard System Statistics" in stats_text

    # Non-admin
    non_admin_update = MagicMock()
    non_admin_update.effective_user.id = 88888
    non_admin_update.message.reply_html = AsyncMock()
    await stats_command(non_admin_update, context)
    non_admin_update.message.reply_html.assert_not_called()


@pytest.mark.asyncio
async def test_feedback_callbacks_and_correction():
    user_id = 67890
    diag_id = 1
    with SessionLocal() as db:
        db.add(User(telegram_id=user_id, language="en"))
        diag = Diagnosis(id=diag_id, user_id=user_id, image_hash="h", crop="Maize")
        db.add(diag)
        db.commit()

    # 1. Helpful feedback
    update_helpful = MagicMock()
    update_helpful.effective_user.id = user_id
    update_helpful.callback_query.data = f"fb:helpful:{diag_id}"
    update_helpful.callback_query.answer = AsyncMock()
    update_helpful.callback_query.edit_message_reply_markup = AsyncMock()
    update_helpful.callback_query.message.reply_html = AsyncMock()
    context = MagicMock()

    await feedback_callback_handler(update_helpful, context)
    with SessionLocal() as db:
        fb = db.query(Feedback).filter(Feedback.diagnosis_id == diag_id).first()
        assert fb is not None
        assert fb.rating == "helpful"

    # 2. Not Correct feedback
    update_nc = MagicMock()
    update_nc.effective_user.id = user_id
    update_nc.callback_query.data = f"fb:not_correct:{diag_id}"
    update_nc.callback_query.answer = AsyncMock()
    update_nc.callback_query.edit_message_reply_markup = AsyncMock()
    update_nc.callback_query.message.reply_html = AsyncMock()
    context.user_data = {}

    state = await feedback_callback_handler(update_nc, context)
    assert state == WAITING_FOR_CORRECTION
    assert "feedback_id" in context.user_data

    # 3. Farmer types correction
    update_text = MagicMock()
    update_text.effective_user.id = user_id
    update_text.message.text = "Fall Armyworm"
    update_text.message.reply_html = AsyncMock()

    await correction_text_handler(update_text, context)
    with SessionLocal() as db:
        fb_updated = db.query(Feedback).filter(Feedback.rating == "not_correct").first()
        assert fb_updated.correct_label == "Fall Armyworm"
