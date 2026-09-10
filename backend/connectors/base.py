from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

import httpx


@dataclass
class NormalizedObservation:
    external_id: str
    source: str
    event_type: str
    title: str
    latitude: float | None
    longitude: float | None
    observed_at: datetime | None
    severity: float = 0.0
    severity_label: str = "info"
    properties: dict[str, Any] = field(default_factory=dict)
    raw: dict[str, Any] = field(default_factory=dict)


class Connector:
    key: str = "base"
    name: str = "Base Connector"
    event_type: str = "unknown"
    url: str = ""

    def fetch(self) -> list[NormalizedObservation]:
        raise NotImplementedError


def clamp01(value: float) -> float:
    return max(0.0, min(1.0, value))


def severity_label_from_score(score: float) -> str:
    if score >= 0.85:
        return "extreme"
    if score >= 0.65:
        return "severe"
    if score >= 0.45:
        return "moderate"
    if score >= 0.25:
        return "minor"
    return "info"


def get_json(
    url: str,
    params: dict[str, Any] | None = None,
) -> dict:
    with httpx.Client(timeout=30.0) as client:
        response = client.get(url, params=params)
        response.raise_for_status()
        return response.json()
