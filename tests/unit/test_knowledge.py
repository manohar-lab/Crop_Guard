"""Unit tests for Stage 2 - Treatment Knowledge Base."""

import json
from pathlib import Path

from crop_guard.knowledge.loader import (
    find_by_disease,
    get_catalog_keys,
    get_treatment,
    is_banned,
)
from crop_guard.knowledge.validate import validate_catalog


def test_catalog_keys_and_count():
    keys = get_catalog_keys()
    assert len(keys) >= 30
    assert "mancozeb_75_wp" in keys
    assert "neem_oil_1500_ppm" in keys
    assert "zinc_sulphate_hepta_foliar" in keys


def test_get_treatment():
    treatment = get_treatment("mancozeb_75_wp")
    assert treatment is not None
    assert treatment["type"] == "fungicide"
    assert "en" in treatment["display_name"]
    assert "hi" in treatment["display_name"]
    assert "ta" in treatment["display_name"]
    assert "te" in treatment["display_name"]
    assert "kn" in treatment["display_name"]
    assert "per_litre_water" in treatment["dose"]
    assert "per_acre" in treatment["dose"]
    assert len(treatment["safety"]) > 0
    assert treatment["source"] != ""


def test_find_by_disease():
    treatments = find_by_disease("tomato", "early_blight")
    assert len(treatments) >= 2
    keys = [t["key"] for t in treatments]
    assert "mancozeb_75_wp" in keys
    assert "copper_oxychloride_50_wp" in keys

    rice_treatments = find_by_disease("rice", "blast")
    assert any(t["key"] == "tricyclazole_75_wp" for t in rice_treatments)


def test_banned_pesticides_check():
    assert is_banned("Monocrotophos 36% SL")
    assert is_banned("Endosulfan")
    assert is_banned("nuvacron")  # alias for monocrotophos
    assert is_banned("phorate 10g")
    assert not is_banned("Mancozeb 75% WP")
    assert not is_banned("Neem Oil 1500 PPM")


def test_validate_catalog_current_passes():
    k_dir = Path(__file__).parents[2] / "crop_guard" / "knowledge"
    is_valid, errors, warnings = validate_catalog(
        k_dir / "treatments.json", k_dir / "banned_pesticides.json"
    )
    assert is_valid, f"Validation errors: {errors}"
    assert len(warnings) >= 1  # flags TO_BE_VERIFIED entries in dev


def test_validate_catalog_rejects_to_be_verified_if_verified_is_true(tmp_path):
    bad_treatment = [
        {
            "key": "bad_item",
            "type": "fungicide",
            "display_name": {"en": "Bad", "hi": "बुरा", "kn": "ಕೆಟ್ಟ", "ta": "மோசமான", "te": "చెడు"},
            "active_ingredient": "Something",
            "dose": {
                "per_litre_water": "TO_BE_VERIFIED",
                "per_acre": "1 kg",
                "notes": "Testing",
            },
            "application": "Spray foliage",
            "safety": ["Wear gloves"],
            "avoid_when": [],
            "applicable_to": ["tomato:early_blight"],
            "source": "Test source",
            "verified": True,  # INVALID: cannot be true with TO_BE_VERIFIED!
        }
    ]
    t_file = tmp_path / "treatments.json"
    b_file = tmp_path / "banned.json"
    t_file.write_text(json.dumps(bad_treatment), encoding="utf-8")
    b_file.write_text(json.dumps({"banned_pesticides": []}), encoding="utf-8")

    is_valid, errors, _ = validate_catalog(t_file, b_file)
    assert not is_valid
    assert any("TO_BE_VERIFIED" in err for err in errors)


def test_validate_catalog_rejects_missing_safety_or_source(tmp_path):
    bad_treatment = [
        {
            "key": "incomplete_item",
            "type": "fungicide",
            "display_name": {"en": "Bad", "hi": "बुरा", "kn": "ಕೆಟ್ಟ", "ta": "மோசமான", "te": "చెడు"},
            "active_ingredient": "Something",
            "dose": {
                "per_litre_water": "2 g",
                "per_acre": "1 kg",
                "notes": "Testing",
            },
            "application": "Spray foliage",
            "safety": [],  # INVALID: empty safety
            "source": "",  # INVALID: empty source
            "verified": False,
        }
    ]
    t_file = tmp_path / "treatments.json"
    b_file = tmp_path / "banned.json"
    t_file.write_text(json.dumps(bad_treatment), encoding="utf-8")
    b_file.write_text(json.dumps({"banned_pesticides": []}), encoding="utf-8")

    is_valid, errors, _ = validate_catalog(t_file, b_file)
    assert not is_valid
    assert any("safety" in err for err in errors)
    assert any("source" in err for err in errors)
