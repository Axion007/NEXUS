from __future__ import annotations

from datetime import datetime
from typing import Any

import httpx

from backend.connectors.base import (
    Connector,
    NormalizedObservation,
    clamp01,
    severity_label_from_score,
)


class NASAEONETConnector(Connector):
    key = "nasa_eonet"
    name = "NASA EONET"
    event_type = "natural_event"
    url = "https://eonet.gsfc.nasa.gov/api/v3/events"

    def fetch(self) -> list[NormalizedObservation]:
        response = httpx.get(
            self.url,
            params={"status": "open", "limit": 1000},
            timeout=30.0,
        )
        response.raise_for_status()
        data = response.json()

        observations = []

        for event in data.get("events", []):
            geometries = event.get("geometry") or []

            if not geometries:
                continue

            geometry = geometries[-1]
            coordinates = geometry.get("coordinates")

            if not isinstance(coordinates, list) or len(coordinates) < 2:
                continue

            try:
                longitude = float(coordinates[0])
                latitude = float(coordinates[1])
            except (TypeError, ValueError):
                continue

            observed_at = None
            date_value = geometry.get("date")

            if date_value:
                try:
                    observed_at = datetime.fromisoformat(
                        date_value.replace("Z", "+00:00")
                    )
                except ValueError:
                    observed_at = None

            categories = event.get("categories") or []
            category_names = [
                category.get("title")
                for category in categories
                if category.get("title")
            ]

            category_text = ", ".join(category_names)

            severity = 0.35

            title = event.get("title") or "NASA natural event"

            observations.append(
                NormalizedObservation(
                    external_id=str(event.get("id")),
                    source=self.key,
                    event_type=self.event_type,
                    title=title,
                    latitude=latitude,
                    longitude=longitude,
                    observed_at=observed_at,
                    severity=clamp01(severity),
                    severity_label=severity_label_from_score(severity),
                    properties={
                        "categories": category_names,
                        "category_text": category_text,
                        "description": event.get("description"),
                        "link": event.get("link"),
                        "geometry_type": geometry.get("type"),
                    },
                    raw=event,
                )
            )

        return observations
