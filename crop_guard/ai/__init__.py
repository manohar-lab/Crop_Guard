"""CropGuard AI diagnosis and safety package."""

from crop_guard.ai.classifier import Classifier, NoOpClassifier
from crop_guard.ai.diagnose import create_fallback_diagnosis, diagnose
from crop_guard.ai.safety import (
    apply_safety_pipeline,
    is_agricultural_image,
    sanitize_user_description,
)
from crop_guard.ai.schemas import (
    CropIdentificationSchema,
    DiagnosisItemSchema,
    DiagnosisResult,
    ImageQualitySchema,
)

__all__ = [
    "Classifier",
    "CropIdentificationSchema",
    "DiagnosisItemSchema",
    "DiagnosisResult",
    "ImageQualitySchema",
    "NoOpClassifier",
    "apply_safety_pipeline",
    "create_fallback_diagnosis",
    "diagnose",
    "is_agricultural_image",
    "sanitize_user_description",
]
