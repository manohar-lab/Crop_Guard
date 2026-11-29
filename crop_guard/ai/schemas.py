"""Pydantic schemas for CropGuard AI diagnosis."""


from pydantic import BaseModel, Field, field_validator


class ImageQualitySchema(BaseModel):
    """Assessment of the crop photo usability."""

    usable: bool = Field(default=True, description="Whether the image is clear enough for diagnosis.")
    issues: list[str] = Field(default_factory=list, description="Visual defects like blur, darkness, distance.")
    retake_tips: list[str] = Field(default_factory=list, description="Suggestions to take a better photo.")


class CropIdentificationSchema(BaseModel):
    """Crop identification details."""

    name: str = Field(..., description="Crop name in English (e.g. Tomato, Rice, Potato, Wheat).")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence in crop identification.")


class DiagnosisItemSchema(BaseModel):
    """A single differential diagnosis."""

    name: str = Field(..., description="Name of the disease, pest, nutrient deficiency, or 'Healthy Plant'.")
    type: str = Field(
        ...,
        description="Category: fungal, bacterial, viral, pest, nutrient, abiotic, or healthy.",
    )
    confidence: float = Field(..., ge=0.0, le=1.0, description="Model confidence between 0 and 1.")
    evidence: list[str] = Field(default_factory=list, description="Visual observations supporting this diagnosis.")
    severity: str = Field(
        default="moderate",
        description="Severity level: mild, moderate, or severe.",
    )
    treatment_keys: list[str] = Field(
        default_factory=list,
        description="Keys from the TREATMENT_CATALOG. Never include raw doses.",
    )
    cultural_practices: list[str] = Field(
        default_factory=list,
        description="Agronomic/cultural steps (e.g. sanitation, pruning, aeration).",
    )

    @field_validator("confidence")
    @classmethod
    def round_conf(cls, v: float) -> float:
        return round(v, 3)


class DiagnosisResult(BaseModel):
    """Complete diagnosis response payload."""

    image_quality: ImageQualitySchema = Field(default_factory=ImageQualitySchema)
    crop: CropIdentificationSchema
    diagnoses: list[DiagnosisItemSchema] = Field(default_factory=list)
    clarifying_questions: list[str] = Field(default_factory=list)
    needs_expert_review: bool = Field(default=False)
    farmer_summary: str = Field(default="")

    # Execution telemetry
    latency_ms: int | None = None
    model_version: str | None = None
    raw_response: str | None = None
    tokens_used: dict | None = None
    is_fallback: bool = False
