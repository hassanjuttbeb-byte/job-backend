"""Persistence helpers for latest uploaded CV analysis profile."""

from __future__ import annotations

import json
from pathlib import Path

from app.models.schemas import CVAnalysis

PROFILE_PATH = Path("uploads/latest_cv_profile.json")


def save_latest_cv_profile(analysis: CVAnalysis) -> None:
    """Persist latest CV analysis for downstream search personalization."""
    PROFILE_PATH.parent.mkdir(parents=True, exist_ok=True)
    PROFILE_PATH.write_text(
        json.dumps(analysis.model_dump(), ensure_ascii=True, indent=2),
        encoding="utf-8",
    )


def load_latest_cv_profile() -> CVAnalysis | None:
    """Load latest CV analysis profile if present."""
    if not PROFILE_PATH.exists():
        return None

    try:
        payload = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
        return CVAnalysis(**payload)
    except (json.JSONDecodeError, ValueError, TypeError):
        return None
