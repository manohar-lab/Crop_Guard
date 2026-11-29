"""AI Diagnosis Service calling Anthropic API with retry and validation."""

import asyncio
import base64
import json
import logging
import re
import time
from typing import Any

import anthropic

from crop_guard.ai.prompts import build_system_prompt, build_user_prompt
from crop_guard.ai.schemas import (
    CropIdentificationSchema,
    DiagnosisItemSchema,
    DiagnosisResult,
    ImageQualitySchema,
)
from crop_guard.config import get_settings
from crop_guard.knowledge.loader import get_catalog_keys

logger = logging.getLogger(__name__)


def extract_json_from_response(text: str) -> str:
    """Extract clean JSON string from LLM output, removing any markdown code blocks."""
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s*```$", "", text)
    # Match the outermost JSON object if extra text exists
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if match:
        return match.group(0)
    return text


def create_fallback_diagnosis(
    language: str, reason: str = "temporary_service_error"
) -> DiagnosisResult:
    """Generate safe fallback diagnosis result when API calls or parsing fail."""
    fallback_messages = {
        "en": "We could not complete the automated diagnosis at this moment. Please retake a clear photo in good daylight and try again, or consult your local Krishi Vigyan Kendra.",
        "hi": "हम इस समय स्वचालित निदान पूरा नहीं कर सके। कृपया अच्छी रोशनी में एक स्पष्ट फोटो लें और पुन: प्रयास करें, या कृषि विज्ञान केंद्र से संपर्क करें।",
        "kn": "ಈ ಸಮಯದಲ್ಲಿ ಸ್ವಯಂಚಾಲಿತ ರೋಗನಿರ್ಣಯವನ್ನು ಪೂರ್ಣಗೊಳಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಸ್ಪಷ್ಟವಾದ ಫೋಟೋ ತೆಗೆದು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
        "ta": "இந்த நேரத்தில் தானியங்கி நோயறிதலை முடிக்க முடியவில்லை. தயவுசெய்து தெளிவான புகைப்படம் எடுத்து மீண்டும் முயற்சிக்கவும்.",
        "te": "ఈ సమయంలో స్వయంచాలక నిర్ధారణ పూర్తి కాలేదు. దయచేసి స్పష్టమైన ఫోటో తీసి మళ్లీ ప్రయత్నించండి.",
    }
    summary = fallback_messages.get(language, fallback_messages["en"])

    return DiagnosisResult(
        image_quality=ImageQualitySchema(
            usable=True,
            issues=[reason],
            retake_tips=["Take a close-up photo showing distinct leaf symptoms in daylight."],
        ),
        crop=CropIdentificationSchema(name="Unknown", confidence=0.0),
        diagnoses=[
            DiagnosisItemSchema(
                name="Inconclusive Diagnosis",
                type="abiotic",
                confidence=0.0,
                evidence=["Visual symptoms could not be conclusively determined by the AI."],
                severity="moderate",
                treatment_keys=[],
                cultural_practices=["Inspect crops for spread and consult local agricultural officer."],
            )
        ],
        clarifying_questions=["Which crop is this, and how long have the symptoms been present?"],
        needs_expert_review=True,
        farmer_summary=summary,
        is_fallback=True,
    )


async def diagnose(
    image_bytes: bytes,
    description: str | None = None,
    language: str = "en",
    crop_hint: str | None = None,
    anthropic_client: anthropic.AsyncAnthropic | None = None,
) -> DiagnosisResult:
    """Diagnose crop condition from image bytes and farmer description.

    Args:
        image_bytes: Processed JPEG image bytes.
        description: Farmer's description of symptoms.
        language: ISO language code ('en', 'hi', 'kn', 'ta', 'te').
        crop_hint: Optional crop name hint.
        anthropic_client: Optional injected AsyncAnthropic client (for testing).

    Returns:
        Validated DiagnosisResult.
    """
    settings = get_settings()
    client = anthropic_client or anthropic.AsyncAnthropic(
        api_key=settings.anthropic_api_key or "dummy_key",
        timeout=30.0,
    )

    catalog_keys = get_catalog_keys()
    system_prompt = build_system_prompt(language=language, catalog_keys=catalog_keys)
    user_prompt = build_user_prompt(description=description, crop_hint=crop_hint)

    b64_img = base64.b64encode(image_bytes).decode("utf-8")

    messages = [
        {
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": "image/jpeg",
                        "data": b64_img,
                    },
                },
                {"type": "text", "text": user_prompt},
            ],
        }
    ]

    start_time = time.perf_counter()
    max_retries = 2
    raw_response_text = ""
    token_usage: dict[str, Any] = {}

    for attempt in range(max_retries + 1):
        try:
            logger.info("Calling Anthropic diagnosis API", extra={"attempt": attempt + 1})
            response = await client.messages.create(
                model=settings.claude_model,
                max_tokens=1500,
                temperature=0.1,
                system=system_prompt,
                messages=messages,
            )

            if response.content:
                raw_response_text = response.content[0].text
            if hasattr(response, "usage") and response.usage:
                token_usage = {
                    "input_tokens": response.usage.input_tokens,
                    "output_tokens": response.usage.output_tokens,
                }

            # Attempt JSON parsing
            clean_json = extract_json_from_response(raw_response_text)
            parsed_dict = json.loads(clean_json)
            result = DiagnosisResult.model_validate(parsed_dict)

            latency_ms = int((time.perf_counter() - start_time) * 1000)
            result.latency_ms = latency_ms
            result.model_version = settings.claude_model
            result.raw_response = raw_response_text
            result.tokens_used = token_usage

            logger.info(
                "Diagnosis completed successfully",
                extra={
                    "latency_ms": latency_ms,
                    "crop": result.crop.name,
                    "top_diag": result.diagnoses[0].name if result.diagnoses else "None",
                    "confidence": result.diagnoses[0].confidence if result.diagnoses else 0.0,
                },
            )
            return result

        except (json.JSONDecodeError, ValueError) as json_err:
            logger.warning(
                "JSON decode error from Claude response; retrying with formatting nudge",
                extra={"attempt": attempt, "error": str(json_err)},
            )
            if attempt < max_retries:
                # Add correction message to retry
                messages.append({"role": "assistant", "content": raw_response_text})
                messages.append(
                    {
                        "role": "user",
                        "content": "Your previous response was not valid JSON. Please reply with ONLY the pure JSON object without markdown formatting.",
                    }
                )
                continue
            else:
                break

        except (anthropic.RateLimitError, anthropic.InternalServerError) as api_err:
            logger.warning(
                "Anthropic transient API error; backing off",
                extra={"attempt": attempt, "error": str(api_err)},
            )
            if attempt < max_retries:
                sleep_s = 2.0 ** (attempt + 1)
                await asyncio.sleep(sleep_s)
                continue
            else:
                break

        except Exception:
            logger.error("Unhandled error during crop diagnosis API call", exc_info=True)
            break

    # If all attempts fail, return safe fallback
    latency_ms = int((time.perf_counter() - start_time) * 1000)
    fallback = create_fallback_diagnosis(language=language)
    fallback.latency_ms = latency_ms
    fallback.model_version = settings.claude_model
    fallback.raw_response = raw_response_text
    return fallback
