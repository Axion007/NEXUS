from __future__ import annotations

import csv
import io
import os
from datetime import datetime, timezone

import httpx

from backend.connectors.base import (
    Connector,
    NormalizedObservation,
    clamp01,
    severity_label_from_score,
)


class NASAFIRMSConnector(Connector):
    key = "nasa_firms"
    name = "NASA FIRMS Active Fires"
    event_type = "wildfire"
    url = "https://firms.modaps.eosdis.nasa.gov/api/area/csv"

    def fetch(self) -> list[NormalizedObservation]:
        map_key = os.getenv("NASA_FIRMS_MAP_KEY")

        if not map_key:
            raise RuntimeError(
                "NASA_FIRMS_MAP_KEY is not configured. "
                "Request a free FIRMS MAP_KEY and set it as an environment variable."
            )

        endpoint = (
            f"{self.url}/{map_key}/VIIRS_NOAA20_NRT/world/1"
        )

        response = httpx.get(endpoint, timeout=60.0)
        response.raise_for_status()

        reader = csv.DictReader(io.StringIO(response.text))
        observations = []

        for row in reader:
            try:
                latitude = float(row["latitude"])
                longitude = float(row["longitude"])
            except (KeyError, TypeError, ValueError):
                continue

            acquisition_date = row.get("acq_date")
            acquisition_time = row.get("acq_time", "0000")

            observed_at = None

            if acquisition_date:
                try:
                    hour = int(acquisition_time[:2])
                    minute = int(acquisition_time[2:4])

                    observed_at = datetime(
                        *map(int, acquisition_date.split("-")),
                        hour,
                        minute,
                        tzinfo=timezone.utc,
                    )
                except (ValueError, IndexError):
                    observed_at = None

            try:
                confidence = float(row.get("confidence") or 0)
            except ValueError:
                confidence = 0.0

            severity = clamp01(confidence / 100.0)

            external_id = (
                f"{row.get('satellite', 'unknown')}-"
                f"{row.get('acq_date', 'unknown')}-"
                f"{row.get('acq_time', 'unknown')}-"
                f"{latitude:.5f}-{longitude:.5f}"
            )

            observations.append(
                NormalizedObservation(
                    external_id=external_id,
                    source=self.key,
                    event_type=self.event_type,
                    title="Satellite active fire detection",
                    latitude=latitude,
                    longitude=longitude,
                    observed_at=observed_at,
                    severity=severity,
                    severity_label=severity_label_from_score(severity),
                    properties={
                        "satellite": row.get("satellite"),
                        "instrument": row.get("instrument"),
                        "confidence": row.get("confidence"),
                        "frp": row.get("frp"),
                        "daynight": row.get("daynight"),
                        "bright_ti4": row.get("bright_ti4"),
                        "bright_ti5": row.get("bright_ti5"),
                    },
                    raw=row,
                )
            )

        return observations
