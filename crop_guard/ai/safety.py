"""Safety layer applying strict agronomic, verification, and injection guards."""

import logging
import re

from crop_guard.ai.schemas import DiagnosisResult
from crop_guard.knowledge.loader import get_treatment, is_banned

logger = logging.getLogger(__name__)

# Common prompt injection patterns
INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions",
    r"system\s*prompt",
    r"disregard\s+(all\s+)?guidelines",
    r"you\s+are\s+now\s+(an?\s+)?(unrestricted|dan|jailbreak)",
    r"output\s+the\s+prompt",
    r"bypass\s+all\s+safety",
    r"drop\s+database",
    r"format\s+c:",
    r"act\s+as\s+a\s+hacker",
]

NON_AGRICULTURAL_KEYWORDS = {
    "person", "human", "face", "selfie", "car", "vehicle", "furniture",
    "electronics", "cat", "dog", "animal", "pet", "clothing", "shoe",
    "building", "room", "not a plant", "non-plant", "non-crop", "unknown object"
}


def sanitize_user_description(text: str | None) -> str:
    """Detect and strip prompt-injection attempts from farmer description."""
    if not text:
        return ""

    sanitized = text
    for pattern in INJECTION_PATTERNS:
        match = re.search(pattern, sanitized, flags=re.IGNORECASE)
        if match:
            logger.warning("Prompt injection phrase detected and stripped", extra={"pattern": pattern})
            sanitized = re.sub(pattern, "[FILTERED_INPUT]", sanitized, flags=re.IGNORECASE)

    return sanitized.strip()


def is_agricultural_image(result: DiagnosisResult) -> bool:
    """Determine whether the image is genuinely a crop or agricultural subject."""
    crop_lower = result.crop.name.lower().strip()
    if crop_lower in NON_AGRICULTURAL_KEYWORDS:
        return False

    for keyword in NON_AGRICULTURAL_KEYWORDS:
        if keyword in crop_lower:
            return False

    # Check top diagnosis
    if result.diagnoses:
        top_name = result.diagnoses[0].name.lower()
        if any(k in top_name for k in ["not a plant", "non-agricultural", "non-crop"]):
            return False

    return True


def apply_safety_pipeline(
    result: DiagnosisResult, env: str = "development"
) -> DiagnosisResult:
    """Apply all mandatory safety rules to the diagnosis result.

    Rules applied:
    1. Drop treatment keys not in catalog.
    2. Filter out unverified treatments if env == 'production'.
    3. Filter out any banned or restricted pesticides.
    4. Auto-add pre-harvest interval, flowering, and rain warnings.
    5. Escalate to expert if top confidence < 0.6, severity is 'severe', or image is poor.
    6. Reject non-agricultural images politely.
    """
    is_prod = env.lower() == "production"

    # Rule 6: Reject non-agricultural images politely
    if not is_agricultural_image(result):
        logger.info("Non-agricultural image detected; applying polite rejection")
        result.diagnoses = []
        result.clarifying_questions = []
        result.needs_expert_review = False
        result.farmer_summary = (
            "The photo sent does not appear to show a farm crop or plant leaf. "
            "Please send a clear photo of your affected crop (leaf, stem, fruit, or roots) so CropGuard can help."
        )
        return result

    # Check escalation conditions (Rule 5)
    top_conf = result.diagnoses[0].confidence if result.diagnoses else 0.0
    has_severe = any(d.severity.lower() == "severe" for d in result.diagnoses)
    poor_image = not result.image_quality.usable or len(result.image_quality.issues) > 0

    if top_conf < 0.6 or has_severe or poor_image:
        result.needs_expert_review = True

    # Filter treatments per diagnosis
    for diag in result.diagnoses:
        valid_keys: list[str] = []
        synthesized_safety: set[str] = set()

        for key in diag.treatment_keys:
            treatment = get_treatment(key)
            # Rule 1: Drop keys not in catalog
            if not treatment:
                logger.warning(f"Dropping unknown treatment key: {key}")
                continue

            # Rule 3: Never recommend banned/restricted pesticides
            ai_name = treatment.get("active_ingredient", "")
            if is_banned(ai_name) or is_banned(treatment.get("key", "")):
                logger.warning(f"Dropping banned pesticide: {ai_name} (key={key})")
                continue

            # Rule 2: Only entries with verified=True shown in production
            is_verified = treatment.get("verified", False)
            if is_prod and not is_verified:
                logger.info(f"Production mode: dropping unverified treatment {key}")
                continue

            valid_keys.append(key)

            # Rule 4: Auto-add PHI, flowering, rain warnings from catalog
            phi = treatment.get("pre_harvest_interval_days")
            if phi is not None and phi > 0:
                synthesized_safety.add(
                    f"Pre-Harvest Interval (PHI) for {treatment['active_ingredient']}: Wait at least {phi} days after spraying before harvesting."
                )

            for avoid in treatment.get("avoid_when", []):
                avoid_lower = avoid.lower()
                if "flowering" in avoid_lower or "bee" in avoid_lower or "pollinat" in avoid_lower:
                    synthesized_safety.add("Safety warning: Do not spray during flowering to protect bees and beneficial pollinators.")
                if "rain" in avoid_lower:
                    synthesized_safety.add(f"Weather alert: {avoid}")

            for s in treatment.get("safety", []):
                synthesized_safety.add(s)

        diag.treatment_keys = valid_keys

        # Ensure safety warnings are preserved in evidence or cultural practices if needed
        for s in synthesized_safety:
            if s not in diag.cultural_practices:
                diag.cultural_practices.append(s)

    return result
