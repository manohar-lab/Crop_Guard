"""Internationalization and localization helper service."""


SUPPORTED_LANGUAGES: list[str] = ["en", "hi", "kn", "ta", "te"]

LANGUAGE_LABELS: dict[str, str] = {
    "en": "🇬🇧 English",
    "hi": "🇮🇳 हिंदी (Hindi)",
    "kn": "🌾 ಕನ್ನಡ (Kannada)",
    "ta": "🌾 தமிழ் (Tamil)",
    "te": "🌾 తెలుగు (Telugu)",
}

CONFIDENCE_MAP = {
    "high": {
        "en": "High",
        "hi": "उच्च (विश्वसनीय)",
        "kn": "ಹೆಚ್ಚಿನ",
        "ta": "உயர்",
        "te": "ఎక్కువ",
    },
    "medium": {
        "en": "Medium",
        "hi": "मध्यम",
        "kn": "ಮಧ್ಯಮ",
        "ta": "நடுத்தர",
        "te": "మధ్యస్థం",
    },
    "low": {
        "en": "Low (Uncertain)",
        "hi": "कम (अनिश्चित)",
        "kn": "ಕಡಿಮೆ (ಅನಿಶ್ಚಿತ)",
        "ta": "குறைந்த (உறுதியற்ற)",
        "te": "తక్కువ (అనిశ్చిత)",
    },
}

LABELS = {
    "crop": {"en": "Crop", "hi": "फसल", "kn": "ಬೆಳೆ", "ta": "பயிர்", "te": "పంట"},
    "likely_problem": {"en": "Likely Problem", "hi": "संभावित समस्या", "kn": "ಸಾಧ್ಯವಿರುವ ಸಮಸ್ಯೆ", "ta": "சாத்தியமான பாதிப்பு", "te": "సంభావ్య సమస్య"},
    "confidence": {"en": "Confidence", "hi": "विश्वास स्तर", "kn": "ಖಚಿತತೆ", "ta": "நம்பகத்தன்மை", "te": "విశ్వాస స్థాయి"},
    "what_i_saw": {"en": "What I Saw", "hi": "लक्षण (देखे गए संकेत)", "kn": "ಕಂಡುಬಂದ ಲಕ್ಷಣಗಳು", "ta": "கண்டறியப்பட்ட அறிகுறிகள்", "te": "కనిపించిన లక్షణాలు"},
    "treatment_steps": {"en": "Treatment Steps", "hi": "उपचार के चरण", "kn": "ಚಿಕಿತ್ಸಾ ಹಂತಗಳು", "ta": "சிகிச்சை முறைகள்", "te": "చికిత్సా దశలు"},
    "step_1_immediate": {"en": "1. Immediate Action", "hi": "1. तत्काल कार्रवाई (सावधानी)", "kn": "1. ತಕ್ಷಣದ ಕ್ರಮ", "ta": "1. உடனடி நடவடிக்கை", "te": "1. తక్షణ చర్య"},
    "step_2_organic": {"en": "2. Organic Treatment", "hi": "2. जैविक उपचार", "kn": "2. ಸಾವಯವ ಚಿಕಿತ್ಸೆ", "ta": "2. இயற்கை/கரிம முறை", "te": "2. సేంద్రీయ చికిత్స"},
    "step_3_chemical": {"en": "3. Chemical Treatment", "hi": "3. रासायनिक उपचार", "kn": "3. ರಾಸಾಯನಿಕ ಚಿಕಿತ್ಸೆ", "ta": "3. இரசாயன முறை", "te": "3. రసాయన చికిత్స"},
    "step_4_fertilizer": {"en": "4. Fertilizer / Nutrient Correction", "hi": "4. खाद व पोषक तत्व सुधार", "kn": "4. ರಸಗೊಬ್ಬರ / ಪೋಷಕಾಂಶ ತಿದ್ದುಪಡಿ", "ta": "4. உர ஊட்டச்சத்து மேலாண்மை", "te": "4. ఎరువులు / పోషకాల దిద్దుబాటు"},
    "safety": {"en": "Safety Warnings", "hi": "सुरक्षा सावधानियां", "kn": "ಸುರಕ್ಷತಾ ಎಚ್ಚರಿಕೆಗಳು", "ta": "பாதுகாப்பு எச்சரிக்கைகள்", "te": "భద్రతా హెచ్చరికలు"},
    "prevention": {"en": "Prevention Tips", "hi": "भविष्य से बचाव के उपाय", "kn": "ತಡೆಗಟ್ಟುವ ಸಲಹೆಗಳು", "ta": "தடுப்பு நடவடிக்கைகள்", "te": "నివారణ చిట్కాలు"},
    "clarifying_questions": {"en": "Questions to Confirm", "hi": "पुष्टि के लिए प्रश्न", "kn": "ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಲು ಪ್ರಶ್ನೆಗಳು", "ta": "உறுதிப்படுத்த கேள்விகள்", "te": "ధృవీకరణ ప్రశ్నలు"},
}


def get_confidence_label(confidence: float, lang: str = "en") -> str:
    """Format numeric confidence as High/Medium/Low in the selected language. Never output raw %."""
    if confidence >= 0.80:
        level = "high"
    elif confidence >= 0.60:
        level = "medium"
    else:
        level = "low"

    return CONFIDENCE_MAP[level].get(lang, CONFIDENCE_MAP[level]["en"])


def get_ui_label(key: str, lang: str = "en") -> str:
    """Get localized section heading label."""
    mapping = LABELS.get(key, {})
    return mapping.get(lang, mapping.get("en", key))
