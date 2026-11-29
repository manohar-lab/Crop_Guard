"""Telegram bot command, callback, and conversation handlers."""

import html
import logging
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import (
    ContextTypes,
    ConversationHandler,
)

from crop_guard.ai.diagnose import diagnose
from crop_guard.ai.safety import apply_safety_pipeline, sanitize_user_description
from crop_guard.bot.keyboards import get_feedback_keyboard, get_language_keyboard
from crop_guard.bot.messages import get_text
from crop_guard.config import get_settings
from crop_guard.db.models import Diagnosis, Feedback, User
from crop_guard.db.session import SessionLocal
from crop_guard.services.formatter import format_diagnosis_html
from crop_guard.services.i18n import SUPPORTED_LANGUAGES
from crop_guard.services.image_utils import assess_and_preprocess_image
from crop_guard.services.ratelimit import default_rate_limiter

logger = logging.getLogger(__name__)

# Conversation States
WAITING_FOR_PHOTO_OR_TEXT = 1
WAITING_FOR_CORRECTION = 2


def _get_or_create_user(session, telegram_id: int) -> User:
    """Retrieve existing user or create a new user record."""
    user = session.get(User, telegram_id)
    if not user:
        user = User(telegram_id=telegram_id, language="en")
        session.add(user)
        session.commit()
    return user


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle /start command: register user and offer language options."""
    telegram_user = update.effective_user
    if not telegram_user or not update.message:
        return ConversationHandler.END

    with SessionLocal() as db:
        user = _get_or_create_user(db, telegram_user.id)
        lang = user.language

    text = get_text("welcome", lang)
    reply_markup = get_language_keyboard()
    await update.message.reply_html(text=text, reply_markup=reply_markup)
    return WAITING_FOR_PHOTO_OR_TEXT


async def language_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle /language command to let user switch language."""
    if not update.message or not update.effective_user:
        return ConversationHandler.END

    with SessionLocal() as db:
        user = _get_or_create_user(db, update.effective_user.id)
        lang = user.language

    text = get_text("welcome", lang)
    await update.message.reply_html(text=text, reply_markup=get_language_keyboard())
    return WAITING_FOR_PHOTO_OR_TEXT


async def language_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle language selection button press."""
    query = update.callback_query
    if not query or not query.data or not update.effective_user:
        return ConversationHandler.END

    await query.answer()
    data = query.data
    if data.startswith("lang:"):
        selected_lang = data.split(":", 1)[1]
        if selected_lang in SUPPORTED_LANGUAGES:
            with SessionLocal() as db:
                user = _get_or_create_user(db, update.effective_user.id)
                user.language = selected_lang
                db.commit()

            ack_text = get_text("language_selected", selected_lang)
            await query.edit_message_text(text=ack_text, parse_mode=ParseMode.HTML)

    return WAITING_FOR_PHOTO_OR_TEXT


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /help command."""
    if not update.message or not update.effective_user:
        return

    with SessionLocal() as db:
        user = _get_or_create_user(db, update.effective_user.id)
        lang = user.language

    await update.message.reply_html(get_text("help_text", lang))


async def history_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /history command: show last 5 diagnoses for user."""
    if not update.message or not update.effective_user:
        return

    with SessionLocal() as db:
        user = _get_or_create_user(db, update.effective_user.id)
        lang = user.language

        stmt = (
            select(Diagnosis)
            .where(Diagnosis.user_id == user.telegram_id)
            .order_by(Diagnosis.created_at.desc())
            .limit(5)
        )
        records = db.execute(stmt).scalars().all()

    if not records:
        await update.message.reply_html(get_text("history_empty", lang))
        return

    lines = [get_text("history_header", lang)]
    for idx, r in enumerate(records, 1):
        dt_str = r.created_at.strftime("%d %b %Y, %H:%M UTC") if r.created_at else ""
        crop = html.escape(r.crop or "Unknown")
        diag = html.escape(r.top_diagnosis or "Unknown")
        conf_str = f"({round(r.confidence * 100)}%)" if r.confidence else ""
        lines.append(f"{idx}. <b>{crop}</b>: {diag} {conf_str}\n   🗓️ <i>{dt_str}</i>")

    await update.message.reply_html("\n".join(lines))


async def delete_my_data_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle /deletemydata command to permanently remove all user records."""
    if not update.message or not update.effective_user:
        return ConversationHandler.END

    with SessionLocal() as db:
        user = db.get(User, update.effective_user.id)
        lang = user.language if user else "en"
        if user:
            db.delete(user)
            db.commit()

    await update.message.reply_html(get_text("delete_data_done", lang))
    return ConversationHandler.END


async def cancel_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle /cancel command to abort current flow."""
    if not update.message or not update.effective_user:
        return ConversationHandler.END

    with SessionLocal() as db:
        user = _get_or_create_user(db, update.effective_user.id)
        lang = user.language

    context.user_data.clear()
    await update.message.reply_html(get_text("cancel_text", lang))
    return ConversationHandler.END


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Admin-only /stats command showing system health and performance."""
    if not update.message or not update.effective_user:
        return

    settings = get_settings()
    if update.effective_user.id not in settings.admin_ids:
        # Silently ignore non-admins
        return

    with SessionLocal() as db:
        user = _get_or_create_user(db, update.effective_user.id)
        lang = user.language

        total_users = db.scalar(select(func.count(User.telegram_id))) or 0
        total_diagnoses = db.scalar(select(func.count(Diagnosis.id))) or 0

        since_24h = datetime.now(UTC) - timedelta(hours=24)
        diagnoses_24h = db.scalar(
            select(func.count(Diagnosis.id)).where(Diagnosis.created_at >= since_24h)
        ) or 0

        helpful_count = db.scalar(
            select(func.count(Feedback.id)).where(Feedback.rating == "helpful")
        ) or 0
        not_correct_count = db.scalar(
            select(func.count(Feedback.id)).where(Feedback.rating == "not_correct")
        ) or 0

        avg_confidence = db.scalar(select(func.avg(Diagnosis.confidence))) or 0.0
        avg_latency = db.scalar(select(func.avg(Diagnosis.latency_ms))) or 0

    stats_msg = get_text(
        "admin_stats",
        lang,
        total_users=total_users,
        total_diagnoses=total_diagnoses,
        diagnoses_24h=diagnoses_24h,
        helpful_count=helpful_count,
        not_correct_count=not_correct_count,
        avg_confidence=float(avg_confidence),
        avg_latency_ms=int(avg_latency),
    )
    await update.message.reply_html(stats_msg)


async def voice_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Politely reject voice messages and remind user to send photo or text."""
    if not update.message or not update.effective_user:
        return

    with SessionLocal() as db:
        user = _get_or_create_user(db, update.effective_user.id)
        lang = user.language

    await update.message.reply_html(get_text("voice_not_supported", lang))


async def process_crop_diagnosis(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    image_bytes: bytes,
    description: str | None,
) -> int:
    """Preprocess image, execute AI diagnosis, apply safety rules, and send formatted response."""
    user_id = update.effective_user.id
    settings = get_settings()

    with SessionLocal() as db:
        user = _get_or_create_user(db, user_id)
        lang = user.language

    # Rate limiting check (10 per hour)
    if not default_rate_limiter.is_allowed(user_id):
        await update.message.reply_html(get_text("rate_limit_exceeded", lang))
        return WAITING_FOR_PHOTO_OR_TEXT

    # 1. Image preprocessing and quality inspection
    assessment = assess_and_preprocess_image(image_bytes)
    if not assessment.usable or not assessment.processed_bytes:
        reasons_text = "\n".join(f"• {html.escape(issue.replace('_', ' ').capitalize())}" for issue in assessment.issues)
        tips_text = "\n".join(f"• {html.escape(tip)}" for tip in assessment.retake_tips)
        error_msg = get_text("unusable_image", lang, reasons=reasons_text, tips=tips_text)
        await update.message.reply_html(error_msg)
        return WAITING_FOR_PHOTO_OR_TEXT

    # 2. Inform user analysis has started
    analyzing_msg = await update.message.reply_html(get_text("analyzing", lang))

    # 3. Sanitize description
    cleaned_description = sanitize_user_description(description)

    # 4. Perform diagnosis
    diag_result = await diagnose(
        image_bytes=assessment.processed_bytes,
        description=cleaned_description,
        language=lang,
    )

    # 5. Apply safety pipeline
    safe_result = apply_safety_pipeline(diag_result, env=settings.env)

    # 6. Save diagnosis to database
    with SessionLocal() as db:
        top_name = safe_result.diagnoses[0].name if safe_result.diagnoses else "Inconclusive"
        top_conf = safe_result.diagnoses[0].confidence if safe_result.diagnoses else 0.0

        db_diag = Diagnosis(
            user_id=user_id,
            image_hash=assessment.image_hash,
            description=cleaned_description[:500] if cleaned_description else None,
            crop=safe_result.crop.name,
            top_diagnosis=top_name,
            confidence=top_conf,
            raw_json=safe_result.model_dump_json(),
            model_version=safe_result.model_version or settings.claude_model,
            latency_ms=safe_result.latency_ms,
        )
        db.add(db_diag)
        db.commit()
        db.refresh(db_diag)
        diagnosis_id = db_diag.id

    # 7. Format and send response
    chunks = format_diagnosis_html(safe_result, lang=lang, is_production=settings.is_production)

    # Delete 'Analyzing...' message
    try:
        await analyzing_msg.delete()
    except Exception:
        pass

    # Send diagnosis chunks
    for i, chunk in enumerate(chunks):
        is_last = (i == len(chunks) - 1)
        reply_markup = get_feedback_keyboard(diagnosis_id, lang) if is_last else None
        await update.message.reply_html(text=chunk, reply_markup=reply_markup)

    context.user_data.clear()
    return WAITING_FOR_PHOTO_OR_TEXT


async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle incoming photo."""
    if not update.message or not update.message.photo:
        return WAITING_FOR_PHOTO_OR_TEXT

    # Pick largest photo
    photo_file = await update.message.photo[-1].get_file()
    photo_bytes = await photo_file.download_as_bytearray()
    caption = update.message.caption or ""

    if caption.strip():
        # Photo and caption sent together
        return await process_crop_diagnosis(update, context, bytes(photo_bytes), caption)

    # Photo sent without caption: check if text follows within 60s
    context.user_data["pending_photo"] = bytes(photo_bytes)
    context.user_data["pending_photo_time"] = datetime.now(UTC)

    # If job_queue is available, we schedule timeout; otherwise process immediately
    if context.job_queue:
        async def scheduled_process(job_ctx):
            pending = job_ctx.job.data.get("photo_bytes")
            upd = job_ctx.job.data.get("update")
            if context.user_data.get("pending_photo"):
                await process_crop_diagnosis(upd, context, pending, description=None)

        context.job_queue.run_once(
            scheduled_process,
            when=60,
            data={"photo_bytes": bytes(photo_bytes), "update": update},
            name=f"timeout_{update.effective_user.id}",
        )
        # Ask user for description while waiting
        with SessionLocal() as db:
            _get_or_create_user(db, update.effective_user.id)
        await update.message.reply_html(
            "📸 <i>Photo received! You can type a short description (crop name, symptoms, duration), or I will proceed automatically in a moment.</i>"
        )
        return WAITING_FOR_PHOTO_OR_TEXT

    # No job queue (e.g. testing) -> process immediately
    return await process_crop_diagnosis(update, context, bytes(photo_bytes), description=None)


async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle text message when waiting for caption or general text."""
    if not update.message or not update.message.text:
        return WAITING_FOR_PHOTO_OR_TEXT

    text = update.message.text.strip()

    # If there is a pending photo waiting for a description
    pending_photo = context.user_data.pop("pending_photo", None)
    if pending_photo:
        return await process_crop_diagnosis(update, context, pending_photo, description=text)

    # Otherwise prompt user to send photo
    with SessionLocal() as db:
        user = _get_or_create_user(db, update.effective_user.id)
        lang = user.language

    await update.message.reply_html(get_text("help_text", lang))
    return WAITING_FOR_PHOTO_OR_TEXT


async def feedback_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle feedback button clicks: Helpful, Not Correct, Send Another, Talk to Expert."""
    query = update.callback_query
    if not query or not query.data or not update.effective_user:
        return WAITING_FOR_PHOTO_OR_TEXT

    await query.answer()
    data = query.data
    user_id = update.effective_user.id

    with SessionLocal() as db:
        user = _get_or_create_user(db, user_id)
        lang = user.language

    if data.startswith("fb:helpful:"):
        diag_id = int(data.split(":")[2])
        with SessionLocal() as db:
            fb = Feedback(diagnosis_id=diag_id, rating="helpful")
            db.add(fb)
            db.commit()
        await query.edit_message_reply_markup(reply_markup=None)
        await query.message.reply_html(get_text("feedback_thanks", lang))
        return WAITING_FOR_PHOTO_OR_TEXT

    elif data.startswith("fb:not_correct:"):
        diag_id = int(data.split(":")[2])
        context.user_data["feedback_diag_id"] = diag_id
        with SessionLocal() as db:
            fb = Feedback(diagnosis_id=diag_id, rating="not_correct")
            db.add(fb)
            db.commit()
            context.user_data["feedback_id"] = fb.id

        await query.edit_message_reply_markup(reply_markup=None)
        await query.message.reply_html(get_text("feedback_ask_label", lang))
        return WAITING_FOR_CORRECTION

    elif data == "act:another":
        await query.message.reply_html(get_text("language_selected", lang))
        return WAITING_FOR_PHOTO_OR_TEXT

    elif data == "act:expert":
        await query.message.reply_html(get_text("expert_escalation", lang))
        return WAITING_FOR_PHOTO_OR_TEXT

    return WAITING_FOR_PHOTO_OR_TEXT


async def correction_text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle farmer's text response specifying what they think the disease is."""
    if not update.message or not update.message.text:
        return WAITING_FOR_PHOTO_OR_TEXT

    correction = update.message.text.strip()
    feedback_id = context.user_data.pop("feedback_id", None)

    with SessionLocal() as db:
        user = _get_or_create_user(db, update.effective_user.id)
        lang = user.language
        if feedback_id:
            fb = db.get(Feedback, feedback_id)
            if fb:
                fb.correct_label = correction[:255]
                db.commit()

    await update.message.reply_html(get_text("feedback_label_saved", lang))
    return WAITING_FOR_PHOTO_OR_TEXT


async def global_error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Global error handler logging exceptions and informing users."""
    logger.error("Exception while handling an update:", exc_info=context.error)

    if isinstance(update, Update) and update.effective_message:
        try:
            with SessionLocal() as db:
                user = db.get(User, update.effective_user.id) if update.effective_user else None
                lang = user.language if user else "en"
            await update.effective_message.reply_html(get_text("error_occurred", lang))
        except Exception:
            pass
