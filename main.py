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
        per_message=False,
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


def run_demo(lang: str = "en") -> None:
    """Run an interactive demonstration of CropGuard diagnosis in the terminal."""
    import asyncio
    from tests.eval.eval_harness import generate_synthetic_crop_image
    from crop_guard.services.image_utils import assess_and_preprocess_image
    from crop_guard.ai.diagnose import diagnose
    from crop_guard.ai.safety import apply_safety_pipeline
    from crop_guard.services.formatter import format_diagnosis_html

    print("\n" + "=" * 60)
    print("🌾 CropGuard Terminal Demo: Analyzing Sample Crop Photo")
    print("=" * 60)

    # 1. Generate sample crop image (Tomato with early blight lesions)
    raw_bytes = generate_synthetic_crop_image(pattern="normal")
    assessment = assess_and_preprocess_image(raw_bytes)
    print(f"\n[1] Image Preprocessed: {assessment.width}x{assessment.height}px | Blur score: {assessment.blur_score} | Usable: {assessment.usable}")

    # 2. Run diagnosis
    sample_symptoms = "Tomato leaves showing circular brown spots with concentric yellow rings for 4 days."
    print(f"[2] Farmer Symptom Input: \"{sample_symptoms}\"")
    print(f"[3] Diagnosing with knowledge base & safety rules...")

    settings = get_settings()
    mock_client = None
    if not settings.anthropic_api_key or settings.anthropic_api_key.startswith("sk-ant-api03-xxx"):
        # Use mock client for demo if no real API key is set
        from unittest.mock import AsyncMock, MagicMock
        import json
        mock_client = AsyncMock()
        mock_resp = MagicMock()
        mock_resp.content = [MagicMock(text=json.dumps({
            "image_quality": {"usable": True, "issues": [], "retake_tips": []},
            "crop": {"name": "Tomato", "confidence": 0.95},
            "diagnoses": [
                {
                    "name": "Early Blight (Alternaria solani)",
                    "type": "fungal",
                    "confidence": 0.88,
                    "evidence": ["Concentric dark rings (target spot pattern)", "Yellow chlorotic halo around lesions", "Affecting lower older leaves first"],
                    "severity": "moderate",
                    "treatment_keys": ["mancozeb_75_wp", "neem_oil_1500_ppm", "urea_foliar_spray_nitrogen"],
                    "cultural_practices": ["Prune and destroy infected lower leaves", "Avoid overhead sprinkler irrigation"],
                }
            ],
            "clarifying_questions": ["Did these spots begin after recent rainfall or high humidity?"],
            "needs_expert_review": False,
            "farmer_summary": "Symptoms indicate Early Blight fungal infection on tomato.",
        }))]
        mock_resp.usage.input_tokens = 450
        mock_resp.usage.output_tokens = 320
        mock_client.messages.create.return_value = mock_resp

    result = asyncio.run(
        diagnose(
            image_bytes=assessment.processed_bytes or raw_bytes,
            description=sample_symptoms,
            language=lang,
            anthropic_client=mock_client,
        )
    )

    # 3. Apply safety pipeline
    safe_result = apply_safety_pipeline(result, env="development")

    # 4. Format HTML output
    chunks = format_diagnosis_html(safe_result, lang=lang, is_production=False)

    print("\n" + "-" * 60)
    print(f"📱 Telegram Formatted Output (Language: {lang.upper()}):")
    print("-" * 60)
    for chunk in chunks:
        # Strip simple HTML tags for clean terminal printing
        clean = chunk.replace("<b>", "").replace("</b>", "").replace("<i>", "").replace("</i>", "")
        print(clean)
    print("-" * 60 + "\n")


def main() -> None:
    """Run bot in Polling, Webhook, or Demo mode."""
    import argparse

    parser = argparse.ArgumentParser(description="CropGuard Telegram Bot")
    parser.add_argument("--demo", action="store_true", help="Run local diagnostic demonstration in terminal")
    parser.add_argument("--lang", default="en", choices=["en", "hi", "kn", "ta", "te"], help="Language for demo mode")
    args = parser.parse_args()

    # Initialize database
    init_db()

    if args.demo:
        run_demo(lang=args.lang)
        return

    settings = get_settings()
    logger.info("Starting CropGuard Bot", extra={"env": settings.env, "model": settings.claude_model})

    if not settings.telegram_bot_token or settings.telegram_bot_token == "DUMMY_TOKEN_FOR_INITIALIZATION":
        print("\n" + "!" * 70)
        print("⚠️  TELEGRAM_BOT_TOKEN is not configured in .env!")
        print("   To connect the live Telegram bot:")
        print("   1. Create a bot with @BotFather on Telegram.")
        print("   2. Copy .env.example to .env and paste your TELEGRAM_BOT_TOKEN and ANTHROPIC_API_KEY.")
        print("   3. Run 'python main.py' again.")
        print("\n💡 TIP: You can test the diagnosis pipeline right now in the terminal:")
        print("   python main.py --demo")
        print("   python main.py --demo --lang hi   (for Hindi)")
        print("!" * 70 + "\n")
        logger.error("Cannot run bot without a valid TELEGRAM_BOT_TOKEN in .env. Exiting.")
        sys.exit(1)

    app = create_application()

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
