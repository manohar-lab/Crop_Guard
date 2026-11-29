"""Unit tests for Stage 6 - Formatter and i18n localization."""

from crop_guard.ai.schemas import (
    CropIdentificationSchema,
    DiagnosisItemSchema,
    DiagnosisResult,
    ImageQualitySchema,
)
from crop_guard.bot.messages import MESSAGES
from crop_guard.services.formatter import format_diagnosis_html, split_telegram_html
from crop_guard.services.i18n import (
    SUPPORTED_LANGUAGES,
    get_confidence_label,
)


def test_every_message_key_exists_in_all_supported_languages():
    """Verify that every single UI key has translations in en, hi, kn, ta, te."""
    for key, lang_dict in MESSAGES.items():
        for lang in SUPPORTED_LANGUAGES:
            assert lang in lang_dict, f"Key '{key}' missing translation for language '{lang}'"
            assert isinstance(lang_dict[lang], str)
            assert len(lang_dict[lang].strip()) > 0, f"Key '{key}' has empty translation for '{lang}'"


def test_confidence_label_never_shows_raw_percentage():
    for lang in SUPPORTED_LANGUAGES:
        high = get_confidence_label(0.92, lang)
        med = get_confidence_label(0.70, lang)
        low = get_confidence_label(0.45, lang)

        for label in [high, med, low]:
            assert "%" not in label
            assert "0." not in label


def test_formatter_html_structure_and_disclaimer():
    result = DiagnosisResult(
        image_quality=ImageQualitySchema(usable=True, issues=[], retake_tips=[]),
        crop=CropIdentificationSchema(name="Tomato", confidence=0.95),
        diagnoses=[
            DiagnosisItemSchema(
                name="Early Blight",
                type="fungal",
                confidence=0.85,
                evidence=["Target-like dark spots with rings", "Lower foliage yellowing"],
                severity="moderate",
                treatment_keys=["mancozeb_75_wp", "neem_oil_1500_ppm"],
                cultural_practices=["Prune lower diseased foliage"],
            )
        ],
        clarifying_questions=["Did the spots start from the ground up?"],
        needs_expert_review=False,
        farmer_summary="Early Blight symptoms detected.",
    )

    chunks = format_diagnosis_html(result, lang="en", is_production=False)
    assert len(chunks) == 1
    text = chunks[0]

    assert "🌾 <b>Crop:</b> Tomato" in text
    assert "Early Blight" in text
    assert "High" in text  # confidence level
    assert "🔍 <b>What I Saw:</b>" in text
    assert "📋 <b>Treatment Steps:</b>" in text
    assert "1. Immediate Action" in text
    assert "2. Organic Treatment" in text
    assert "3. Chemical Treatment" in text
    assert "4. Fertilizer / Nutrient Correction" in text
    assert "Mancozeb 75% WP" in text
    assert "Dose:" in text
    assert "2.0 - 2.5 g" in text  # catalog dose
    assert "🌿 <b>Prevention Tips:</b>" in text
    assert "⚠️ <b>Disclaimer:</b>" in text
    # In dev mode, unverified items have the [⚠️ UNVERIFIED] tag
    assert "[⚠️ UNVERIFIED]" in text


def test_formatter_low_confidence_leads_with_uncertainty_and_questions():
    result = DiagnosisResult(
        image_quality=ImageQualitySchema(usable=True, issues=[], retake_tips=[]),
        crop=CropIdentificationSchema(name="Potato", confidence=0.7),
        diagnoses=[
            DiagnosisItemSchema(
                name="Late Blight",
                type="fungal",
                confidence=0.52,  # Low confidence (< 0.6)
                evidence=["Water-soaked pale spots"],
                severity="moderate",
                treatment_keys=["dimethomorph_50_wp"],
                cultural_practices=[],
            )
        ],
        clarifying_questions=["Is there white fungal growth under the leaf?"],
        needs_expert_review=True,
        farmer_summary="Uncertain diagnosis.",
    )

    chunks = format_diagnosis_html(result, lang="en", is_production=False)
    text = chunks[0]

    # Leads with uncertainty notice
    assert "I'm not fully sure about this diagnosis" in text
    assert "Is there white fungal growth under the leaf?" in text
    assert "Expert Escalation Recommended" in text


def test_split_telegram_html_long_message():
    long_line = "This is a very long line with important crop advice. " * 100
    combined = "\n".join([long_line for _ in range(5)])
    assert len(combined) > 4096

    chunks = split_telegram_html(combined, max_chars=1000)
    assert len(chunks) > 1
    for chunk in chunks:
        assert len(chunk) <= 1000
