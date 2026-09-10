from datetime import datetime, timezone

from backend.connectors.base import (
    Connector,
    NormalizedObservation,
    clamp01,
    get_json,
    severity_label_from_score,
)


class USGSEarthquakeConnector(Connector):
    key = "usgs"
    name = "USGS Earthquakes"
    event_type = "earthquake"
    url = (
        "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/"
        "2.5_day.geojson"
    )

    def fetch(self) -> list[NormalizedObservation]:
        data = get_json(self.url)
        observations = []

        for feature in data.get("features", []):
            properties = feature.get("properties", {}) or {}
            geometry = feature.get("geometry", {}) or {}
            coordinates = geometry.get("coordinates", [])

            if len(coordinates) < 2:
                continue

            longitude = float(coordinates[0])
            latitude = float(coordinates[1])
            depth_km = (
                float(coordinates[2])
                if len(coordinates) > 2 and coordinates[2] is not None
                else None
            )

            magnitude = properties.get("mag")
            magnitude = float(magnitude) if magnitude is not None else 0.0

            observed_at = None
            if properties.get("time") is not None:
                observed_at = datetime.fromtimestamp(
                    properties["time"] / 1000,
                    tz=timezone.utc,
                )

            severity = clamp01(magnitude / 8.0)

            observations.append(
                NormalizedObservation(
                    external_id=feature.get("id", "unknown"),
                    source=self.key,
                    event_type=self.event_type,
                    title=(
                        properties.get("title")
                        or properties.get("place")
                        or f"M{magnitude} earthquake"
                    ),
                    latitude=latitude,
                    longitude=longitude,
                    observed_at=observed_at,
                    severity=severity,
                    severity_label=severity_label_from_score(severity),
                    properties={
                        "magnitude": magnitude,
                        "place": properties.get("place"),
                        "depth_km": depth_km,
                        "felt_reports": properties.get("felt"),
                        "tsunami": bool(properties.get("tsunami")),
                        "alert": properties.get("alert"),
                        "status": properties.get("status"),
                        "source_url": properties.get("url"),
                    },
                    raw=feature,
                )
            )

        return observations
