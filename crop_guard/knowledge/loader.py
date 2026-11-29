"""Knowledge base loader for treatments and banned pesticides."""

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

_KNOWLEDGE_DIR = Path(__file__).parent


@lru_cache(maxsize=1)
def load_banned_pesticides() -> list[dict[str, Any]]:
    """Load list of banned and restricted pesticides in India."""
    banned_path = _KNOWLEDGE_DIR / "banned_pesticides.json"
    if not banned_path.exists():
        return []
    with open(banned_path, encoding="utf-8") as f:
        data = json.load(f)
        return data.get("banned_pesticides", [])


@lru_cache(maxsize=1)
def load_treatments() -> dict[str, dict[str, Any]]:
    """Load all treatments from treatments.json into a dictionary keyed by treatment key."""
    treatments_path = _KNOWLEDGE_DIR / "treatments.json"
    if not treatments_path.exists():
        return {}
    with open(treatments_path, encoding="utf-8") as f:
        data = json.load(f)
        return {item["key"]: item for item in data}


def get_catalog_keys() -> list[str]:
    """Return all treatment keys available in the catalog."""
    return list(load_treatments().keys())


def get_treatment(key: str) -> dict[str, Any] | None:
    """Look up a treatment by its unique catalog key."""
    return load_treatments().get(key)


def get_all_treatments(verified_only: bool = False) -> list[dict[str, Any]]:
    """Return list of all treatments, optionally filtering only verified entries."""
    treatments = list(load_treatments().values())
    if verified_only:
        return [t for t in treatments if t.get("verified") is True]
    return treatments


def find_by_disease(crop: str, disease: str) -> list[dict[str, Any]]:
    """Find treatments applicable to a given crop and disease."""
    target = f"{crop.strip().lower()}:{disease.strip().lower()}"
    matching = []
    for treatment in load_treatments().values():
        applicable = [a.lower() for a in treatment.get("applicable_to", [])]
        if target in applicable or f"*:{disease.strip().lower()}" in applicable:
            matching.append(treatment)
    return matching


def is_banned(name_or_ingredient: str) -> bool:
    """Check if a substance or treatment name is banned or restricted."""
    query = name_or_ingredient.strip().lower()
    for item in load_banned_pesticides():
        banned_name = item.get("name", "").lower()
        if banned_name and banned_name in query:
            return True
        for alias in item.get("aliases", []):
            if alias.lower() in query:
                return True
    return False
