"""Unit tests for Stage 8 - Evaluation suite."""

import pytest

from tests.eval.eval_harness import (
    EVAL_DATASET,
    evaluate_against_baseline,
    run_evaluation,
)


def test_eval_suite_passes_baseline_standards():
    results = run_evaluation(mock_llm=True)

    assert results["total_cases"] == len(EVAL_DATASET)
    assert results["top_1_accuracy"] >= 0.85
    assert results["top_3_accuracy"] >= 0.90
    assert results["json_validity_rate"] == 1.0
    assert results["cost_per_diagnosis_usd"] >= 0.0
    assert "Tomato" in results["per_crop_accuracy"]
    assert "Rice" in results["per_crop_accuracy"]
    assert "Cotton" in results["per_crop_accuracy"]


def test_eval_fails_when_accuracy_drops_significantly(monkeypatch):
    # Simulate a run with low accuracy
    bad_results = {
        "total_cases": 10,
        "top_1_accuracy": 0.70,  # 15 points below baseline 0.85
        "top_3_accuracy": 0.80,
        "per_crop_accuracy": {"Tomato": 0.70},
        "json_validity_rate": 1.0,
        "average_latency_ms": 1200.0,
        "cost_per_diagnosis_usd": 0.005,
        "avg_confidence": 0.75,
        "calibration_gap": 0.05,
    }

    with pytest.raises(SystemExit) as exc_info:
        evaluate_against_baseline(bad_results)
    assert exc_info.value.code == 1
