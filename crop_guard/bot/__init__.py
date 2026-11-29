"""Telegram bot package for CropGuard."""

from crop_guard.bot.keyboards import get_feedback_keyboard, get_language_keyboard
from crop_guard.bot.messages import MESSAGES, get_text

__all__ = [
    "MESSAGES",
    "get_feedback_keyboard",
    "get_language_keyboard",
    "get_text",
]
