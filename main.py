"""CropGuard Telegram Bot - Main Application Entrypoint."""

import logging
import os
import sys

from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ConversationHandler,
    MessageHandler,
    filters,
)

from crop_guard.bot.handlers import (
    WAITING_FOR_CORRECTION,
    WAITING_FOR_PHOTO_OR_TEXT,
    cancel_command,
    correction_text_handler,
    delete_my_data_command,
    feedback_callback_handler,
    global_error_handler,
    help_command,
    history_command,
    language_callback_handler,
    language_command,
    photo_handler,
    start_command,
    stats_command,
    text_handler,
    voice_handler,
)
from crop_guard.config import get_settings
from crop_guard.db.session import init_db
from crop_guard.logging_config import setup_logging

setup_logging("INFO")
logger = logging.getLogger("crop_guard")


def create_application() -> Application:
    """Build and configure the telegram bot Application."""
    settings = get_settings()
    token = settings.telegram_bot_token
    if not token:
        logger.warning("TELEGRAM_BOT_TOKEN is not set. Bot will not connect to Telegram servers.")
        token = "DUMMY_TOKEN_FOR_INITIALIZATION"

    builder = Application.builder().token(token)
    app = builder.build()

    # Main Conversation Handler
    conv_handler = ConversationHandler(
        entry_points=[
            CommandHandler("start", start_command),
            CommandHandler("language", language_command),
            MessageHandler(filters.PHOTO, photo_handler),
            CallbackQueryHandler(language_callback_handler, pattern=r"^lang:"),
        ],
        states={
            WAITING_FOR_PHOTO_OR_TEXT: [
                MessageHandler(filters.PHOTO, photo_handler),
                MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler),
                CallbackQueryHandler(language_callback_handler, pattern=r"^lang:"),
                CallbackQueryHandler(feedback_callback_handler, pattern=r"^(fb:|act:)"),
            ],
            WAITING_FOR_CORRECTION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, correction_text_handler),
            ],
        },
        fallbacks=[
            CommandHandler("cancel", cancel_command),
            CommandHandler("start", start_command),
        ],
        allow_reentry=True,
    )

    app.add_handler(conv_handler)

    # General commands
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("history", history_command))
    app.add_handler(CommandHandler("cancel", cancel_command))
    app.add_handler(CommandHandler("deletemydata", delete_my_data_command))
    app.add_handler(CommandHandler("stats", stats_command))

    # Reject voice messages politely
    app.add_handler(MessageHandler(filters.VOICE, voice_handler))

    # Global callback query handler for any outside conversation
    app.add_handler(CallbackQueryHandler(feedback_callback_handler, pattern=r"^(fb:|act:)"))

    # Global error handler
    app.add_error_handler(global_error_handler)

    return app


def main() -> None:
    """Run bot in Polling or Webhook mode depending on environment."""
    settings = get_settings()
    logger.info("Starting CropGuard Bot", extra={"env": settings.env, "model": settings.claude_model})

    # Initialize database
    init_db()

    app = create_application()

    if not settings.telegram_bot_token or settings.telegram_bot_token == "DUMMY_TOKEN_FOR_INITIALIZATION":
        logger.error("Cannot run bot without a valid TELEGRAM_BOT_TOKEN in .env. Exiting.")
        sys.exit(1)

    webhook_url = os.getenv("WEBHOOK_URL", "")
    port = int(os.getenv("PORT", "8080"))

    if settings.is_production and webhook_url:
        logger.info(f"Running bot in WEBHOOK mode on port {port} -> {webhook_url}")
        app.run_webhook(
            listen="0.0.0.0",
            port=port,
            url_path=settings.telegram_bot_token,
            webhook_url=f"{webhook_url}/{settings.telegram_bot_token}",
        )
    else:
        logger.info("Running bot in POLLING mode (Development)")
        app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
