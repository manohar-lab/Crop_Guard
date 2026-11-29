"""Validation script for CropGuard treatment catalog and banned pesticides."""

import json
import sys
from pathlib import Path

ALLOWED_TYPES = {"fungicide", "insecticide", "bactericide", "fertilizer", "organic", "cultural"}
REQUIRED_LANGUAGES = {"en", "hi", "kn", "ta", "te"}


def validate_catalog(
    treatments_path: Path, banned_path: Path
) -> tuple[bool, list[str], list[str]]:
    """Validate treatment catalog against design constraints.

    Returns:
        (is_valid, errors, warnings)
    """
    errors: list[str] = []
    warnings: list[str] = []

    if not treatments_path.exists():
        return False, [f"Treatments file not found: {treatments_path}"], []

    try:
        with open(treatments_path, encoding="utf-8") as f:
            treatments = json.load(f)
    except Exception as e:
        return False, [f"Failed to parse treatments.json: {e}"], []

    banned_names: list[str] = []
    if banned_path.exists():
        try:
            with open(banned_path, encoding="utf-8") as f:
                banned_data = json.load(f)
                for item in banned_data.get("banned_pesticides", []):
                    banned_names.append(item.get("name", "").lower())
                    for alias in item.get("aliases", []):
                        banned_names.append(alias.lower())
        except Exception as e:
            errors.append(f"Failed to parse banned_pesticides.json: {e}")

    keys_seen = set()

    for idx, entry in enumerate(treatments):
        prefix = f"Entry #{idx+1}"

        # 1. Key validation
        key = entry.get("key")
        if not key or not isinstance(key, str):
            errors.append(f"{prefix}: Missing or invalid 'key'.")
        elif key in keys_seen:
            errors.append(f"{prefix}: Duplicate key '{key}'.")
        else:
            keys_seen.add(key)
            prefix = f"Treatment '{key}'"

        # 2. Type validation
        ttype = entry.get("type")
        if ttype not in ALLOWED_TYPES:
            errors.append(f"{prefix}: Invalid type '{ttype}'. Must be one of {sorted(ALLOWED_TYPES)}.")

        # 3. Display name validation
        dname = entry.get("display_name")
        if not isinstance(dname, dict):
            errors.append(f"{prefix}: 'display_name' must be an object with translations.")
        else:
            missing_langs = REQUIRED_LANGUAGES - set(dname.keys())
            if missing_langs:
                errors.append(f"{prefix}: Missing language translations in display_name: {missing_langs}.")

        # 4. Active ingredient & banned check
        ai = entry.get("active_ingredient", "")
        if not ai or not isinstance(ai, str):
            errors.append(f"{prefix}: Missing or empty 'active_ingredient'.")
        else:
            for b_name in banned_names:
                if b_name and b_name in ai.lower():
                    errors.append(f"{prefix}: Contains banned pesticide active ingredient '{b_name}'.")

        # 5. Dose validation
        dose = entry.get("dose")
        if not isinstance(dose, dict):
            errors.append(f"{prefix}: Missing or invalid 'dose' object.")
        else:
            for field in ["per_litre_water", "per_acre", "notes"]:
                if field not in dose or not isinstance(dose[field], str) or not dose[field].strip():
                    errors.append(f"{prefix}: 'dose' missing non-empty field '{field}'.")

        # 6. Safety validation
        safety = entry.get("safety")
        if not isinstance(safety, list) or len(safety) == 0:
            errors.append(f"{prefix}: 'safety' must be a non-empty list of warnings.")
        else:
            for s in safety:
                if not isinstance(s, str) or not s.strip():
                    errors.append(f"{prefix}: Found empty safety warning item.")

        # 7. Source validation
        source = entry.get("source")
        if not source or not isinstance(source, str) or not source.strip():
            errors.append(f"{prefix}: Missing or empty 'source'. Must cite ICAR/TNAU/CIB&RC or authoritative source.")

        # 8. Verified status check
        verified = entry.get("verified")
        if not isinstance(verified, bool):
            errors.append(f"{prefix}: 'verified' must be a boolean.")

        # Critical rule: cannot be verified if contains TO_BE_VERIFIED
        serialized = json.dumps(entry)
        if "TO_BE_VERIFIED" in serialized:
            if verified is True:
                errors.append(
                    f"{prefix}: Marked 'verified': true but contains 'TO_BE_VERIFIED' fields!"
                )
            else:
                warnings.append(
                    f"{prefix}: Pending agronomist dose verification ('TO_BE_VERIFIED')."
                )

    is_valid = len(errors) == 0
    return is_valid, errors, warnings


def main() -> None:
    """CLI runner for catalog validation."""
    current_dir = Path(__file__).parent
    treatments_path = current_dir / "treatments.json"
    banned_path = current_dir / "banned_pesticides.json"

    is_valid, errors, warnings = validate_catalog(treatments_path, banned_path)

    print("=== CropGuard Knowledge Base Validation ===")
    if warnings:
        print(f"\n[INFO / WARNINGS] ({len(warnings)} items):")
        for w in warnings:
            print(f"  - {w}")

    if not is_valid:
        print(f"\n[FAILED] Validation encountered {len(errors)} error(s):")
        for err in errors:
            print(f"  ERROR: {err}")
        sys.exit(1)

    print(f"\n[SUCCESS] Knowledge base is valid! Checked {len(json.load(open(treatments_path)))} entries.")
    sys.exit(0)


if __name__ == "__main__":
    main()
