"""Inline keyboards and interactive buttons for CropGuard Telegram bot."""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from crop_guard.services.i18n import LANGUAGE_LABELS, SUPPORTED_LANGUAGES

FEEDBACK_LABELS = {
    "helpful": {
        "en": "👍 Helpful",
        "hi": "👍 उपयोगी",
        "kn": "👍 ಉಪಯುಕ್ತ",
        "ta": "👍 பயனுள்ளது",
        "te": "👍 సహాయకరం",
    },
    "not_correct": {
        "en": "❌ Not correct",
        "hi": "❌ सही नहीं है",
        "kn": "❌ ಸರಿಯಿಲ್ಲ",
        "ta": "❌ தவறானது",
        "te": "❌ సరికాదు",
    },
    "another_photo": {
        "en": "📷 Send another photo",
        "hi": "📷 दूसरी फोटो भेजें",
        "kn": "📷 ಮತ್ತೊಂದು ಫೋಟೋ ಕಳುಹಿಸಿ",
        "ta": "📷 மற்றொரு புகைப்படம்",
        "te": "📷 మరో ఫోటో పంపండి",
    },
    "talk_expert": {
        "en": "👨‍🌾 Talk to an expert",
        "hi": "👨‍🌾 विशेषज्ञ से बात करें",
        "kn": "👨‍🌾 ತಜ್ಞರೊಂದಿಗೆ ಮಾತನಾಡಿ",
        "ta": "👨‍🌾 நிபுணருடன் பேச",
        "te": "👨‍🌾 నిపుణుడితో మాట్లాడండి",
    },
}


def get_language_keyboard() -> InlineKeyboardMarkup:
    """Build keyboard for choosing preferred language."""
    buttons = []
    for code in SUPPORTED_LANGUAGES:
        label = LANGUAGE_LABELS.get(code, code)
        buttons.append([InlineKeyboardButton(text=label, callback_data=f"lang:{code}")])
    return InlineKeyboardMarkup(buttons)


def get_feedback_keyboard(diagnosis_id: int, lang: str = "en") -> InlineKeyboardMarkup:
    """Build feedback and action buttons shown after a diagnosis."""
    hlp = FEEDBACK_LABELS["helpful"].get(lang, "👍 Helpful")
    nc = FEEDBACK_LABELS["not_correct"].get(lang, "❌ Not correct")
    ap = FEEDBACK_LABELS["another_photo"].get(lang, "📷 Send another photo")
    exp = FEEDBACK_LABELS["talk_expert"].get(lang, "👨‍🌾 Talk to an expert")

    buttons = [
        [
            InlineKeyboardButton(text=hlp, callback_data=f"fb:helpful:{diagnosis_id}"),
            InlineKeyboardButton(text=nc, callback_data=f"fb:not_correct:{diagnosis_id}"),
        ],
        [
            InlineKeyboardButton(text=ap, callback_data="act:another"),
            InlineKeyboardButton(text=exp, callback_data="act:expert"),
        ],
    ]
    return InlineKeyboardMarkup(buttons)
