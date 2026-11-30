"""Shared score math for rubric v1.1. No I/O, no LLM.

Stored criterion scores stay on the 1–4 rubric scale. Everything public is
shown on an honest 1–5 scale: S5 = 1 + 4 × (S − 1) / 3, so 1 → 1.0, 2.5 → 3.0,
4 → 5.0 (the old S × 5 / 4 turned the lowest score into 1.25).
"""
from __future__ import annotations

import json
from typing import Any, Iterable

from .rubric import MIN_SCORED_CRITERIA

STORED_MIN = 1.0
STORED_MAX = 4.0
DISPLAY_MIN = 1.0
DISPLAY_MAX = 5.0


def five_exact(average: float | None) -> float | None:
    """Unrounded 1–5 value of a 1–4 average."""
    if average is None:
        return None
    value = float(average)
    return DISPLAY_MIN + (DISPLAY_MAX - DISPLAY_MIN) * (value - STORED_MIN) / (STORED_MAX - STORED_MIN)


def to_five(average: float | None) -> float | None:
    """Public 1–5 score with one decimal."""
    value = five_exact(average)
    return None if value is None else round(value, 1)


def delta_to_five(delta: float | None) -> float | None:
    """A difference on the 1–4 scale expressed on the 1–5 scale (× 4/3)."""
    if delta is None:
        return None
    return float(delta) * (DISPLAY_MAX - DISPLAY_MIN) / (STORED_MAX - STORED_MIN)


def quality_rating(average: float | None) -> float | None:
    """0–100 quality rating of a 1–4 average: 100 × (S − 1) / 3."""
    if average is None:
        return None
    return 100.0 * (float(average) - STORED_MIN) / (STORED_MAX - STORED_MIN)


def parse_scores(raw: Any) -> dict[str, Any]:
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, str) and raw.strip():
        try:
            data = json.loads(raw)
        except (TypeError, ValueError):
            return {}
        return data if isinstance(data, dict) else {}
    return {}


def numeric(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not (STORED_MIN <= number <= STORED_MAX):
        return None
    return number


def scored_values(scores: dict[str, Any] | None) -> list[float]:
    return [v for v in (numeric(x) for x in (scores or {}).values()) if v is not None]


def average_of(values: Iterable[float], minimum: int = MIN_SCORED_CRITERIA) -> float | None:
    items = list(values)
    if len(items) < max(1, minimum):
        return None
    return round(sum(items) / len(items), 2)


def overall_from_scores(scores: dict[str, Any] | None) -> float | None:
    """Mean of scored criteria; None when fewer than MIN_SCORED_CRITERIA are scored."""
    return average_of(scored_values(scores))


def effective_average(average_score: Any, scores_raw: Any) -> float | None:
    """The overall 1–4 score to show/use for a stored row.

    Legacy rows (or test fixtures) without per-criterion scores keep their
    stored average. Rows with criteria use only scored ones and return None when
    too few were observable. A stored 0 means "no overall score".
    """
    scores = parse_scores(scores_raw)
    if scores:
        values = scored_values(scores)
        if len(values) < MIN_SCORED_CRITERIA:
            return None
        if average_score is not None and numeric(average_score) is not None:
            return float(average_score)
        return average_of(values)
    return numeric(average_score)
