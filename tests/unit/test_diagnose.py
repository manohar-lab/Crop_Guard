"""Unit tests for Stage 4 - AI Diagnosis Service and Classifier."""

import json
from unittest.mock import AsyncMock, MagicMock

import pytest

from crop_guard.ai.classifier import NoOpClassifier
from crop_guard.ai.diagnose import diagnose, extract_json_from_response
from crop_guard.ai.schemas import (
    CropIdentificationSchema,
    DiagnosisItemSchema,
    DiagnosisResult,
    ImageQualitySchema,
)


def test_classifier_noop():
    classifier = NoOpClassifier()
    label, conf = classifier.predict(b"dummy_image_data")
    assert label == ""
    assert conf == 0.0


def test_extract_json_from_markdown():
    wrapped = "```json\n{\"crop\": {\"name\": \"Tomato\", \"confidence\": 0.9}}\n```"
    extracted = extract_json_from_response(wrapped)
    data = json.loads(extracted)
    assert data["crop"]["name"] == "Tomato"


def test_diagnosis_result_schema_validation():
    result = DiagnosisResult(
        image_quality=ImageQualitySchema(usable=True, issues=[], retake_tips=[]),
        crop=CropIdentificationSchema(name="Tomato", confidence=0.95),
        diagnoses=[
            DiagnosisItemSchema(
                name="Early Blight",
                type="fungal",
                confidence=0.88,
                evidence=["Concentric rings on lower leaves", "Yellow halo around spots"],
                severity="moderate",
                treatment_keys=["mancozeb_75_wp", "neem_oil_1500_ppm"],
                cultural_practices=["Remove lower infected foliage"],
            )
        ],
        clarifying_questions=["Did symptoms appear after recent rain?"],
        needs_expert_review=False,
        farmer_summary="Your tomato crop has early signs of Early Blight.",
    )
    assert result.crop.name == "Tomato"
    assert result.diagnoses[0].confidence == 0.88
    assert "mancozeb_75_wp" in result.diagnoses[0].treatment_keys


@pytest.mark.asyncio
async def test_diagnose_success_with_mocked_client():
    valid_payload = {
        "image_quality": {"usable": True, "issues": [], "retake_tips": []},
        "crop": {"name": "Tomato", "confidence": 0.95},
        "diagnoses": [
            {
                "name": "Early Blight",
                "type": "fungal",
                "confidence": 0.89,
                "evidence": ["Dark concentric brown spots"],
                "severity": "moderate",
                "treatment_keys": ["mancozeb_75_wp"],
                "cultural_practices": ["Prune bottom leaves"],
            }
        ],
        "clarifying_questions": ["When did you first notice the spots?"],
        "needs_expert_review": False,
        "farmer_summary": "Tomato leaves show symptoms of Early Blight fungal infection.",
    }

    mock_client = AsyncMock()
    mock_response = MagicMock()
    mock_content = MagicMock()
    mock_content.text = json.dumps(valid_payload)
    mock_response.content = [mock_content]
    mock_response.usage.input_tokens = 350
    mock_response.usage.output_tokens = 220
    mock_client.messages.create.return_value = mock_response

    result = await diagnose(
        image_bytes=b"dummy_jpeg_bytes",
        description="Leaves have brown spots with rings",
        language="en",
        anthropic_client=mock_client,
    )

    assert result.is_fallback is False
    assert result.crop.name == "Tomato"
    assert result.diagnoses[0].name == "Early Blight"
    assert result.diagnoses[0].confidence == 0.89
    assert result.tokens_used["input_tokens"] == 350
    assert result.latency_ms is not None


@pytest.mark.asyncio
async def test_diagnose_retries_on_malformed_json_and_recovers():
    valid_payload = {
        "image_quality": {"usable": True, "issues": [], "retake_tips": []},
        "crop": {"name": "Rice", "confidence": 0.9},
        "diagnoses": [
            {
                "name": "Rice Blast",
                "type": "fungal",
                "confidence": 0.85,
                "evidence": ["Spindle shaped lesions"],
                "severity": "moderate",
                "treatment_keys": ["tricyclazole_75_wp"],
                "cultural_practices": ["Avoid excess nitrogen"],
            }
        ],
        "clarifying_questions": [],
        "needs_expert_review": False,
        "farmer_summary": "Symptoms indicate rice blast disease.",
    }

    mock_client = AsyncMock()
    # First response: broken JSON
    bad_resp = MagicMock()
    bad_resp.content = [MagicMock(text="Here is the diagnosis: { broken json ...")]
    bad_resp.usage = None

    # Second response: valid JSON
    good_resp = MagicMock()
    good_resp.content = [MagicMock(text=json.dumps(valid_payload))]
    good_resp.usage = None

    mock_client.messages.create.side_effect = [bad_resp, good_resp]

    result = await diagnose(
        image_bytes=b"dummy_bytes",
        language="en",
        anthropic_client=mock_client,
    )

    assert result.is_fallback is False
    assert result.crop.name == "Rice"
    assert mock_client.messages.create.call_count == 2


@pytest.mark.asyncio
async def test_diagnose_returns_safe_fallback_on_unrecoverable_failure():
    mock_client = AsyncMock()
    mock_client.messages.create.side_effect = RuntimeError("API service connection failed")

    result = await diagnose(
        image_bytes=b"dummy_bytes",
        language="hi",
        anthropic_client=mock_client,
    )

    assert result.is_fallback is True
    assert result.needs_expert_review is True
    assert "कृषि विज्ञान केंद्र" in result.farmer_summary
