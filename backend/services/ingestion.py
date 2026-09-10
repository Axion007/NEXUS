import json
from typing import Iterable

from backend.connectors.base import NormalizedObservation
from backend.db.database import get_connection


def save_observations(
    observations: Iterable[NormalizedObservation],
) -> int:
    saved = 0

    with get_connection() as connection:
        for observation in observations:
            cursor = connection.execute(
                """
                INSERT INTO observations (
                    external_id,
                    source,
                    event_type,
                    title,
                    latitude,
                    longitude,
                    observed_at,
                    severity,
                    severity_label,
                    properties_json,
                    raw_json
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(source, external_id)
                DO UPDATE SET
                    title = excluded.title,
                    latitude = excluded.latitude,
                    longitude = excluded.longitude,
                    observed_at = excluded.observed_at,
                    severity = excluded.severity,
                    severity_label = excluded.severity_label,
                    properties_json = excluded.properties_json,
                    raw_json = excluded.raw_json
                """,
                (
                    observation.external_id,
                    observation.source,
                    observation.event_type,
                    observation.title,
                    observation.latitude,
                    observation.longitude,
                    (
                        observation.observed_at.isoformat()
                        if observation.observed_at
                        else None
                    ),
                    observation.severity,
                    observation.severity_label,
                    json.dumps(observation.properties),
                    json.dumps(observation.raw),
                ),
            )

            if cursor.rowcount > 0:
                saved += 1

        connection.commit()

    return saved


def ingest_source(source_key: str) -> dict:
    from backend.connectors import REGISTRY

    if source_key not in REGISTRY:
        raise ValueError(f"Unknown connector: {source_key}")

    connector = REGISTRY[source_key]
    observations = connector.fetch()
    saved = save_observations(observations)

    return {
        "source": source_key,
        "fetched": len(observations),
        "saved_or_updated": saved,
    }


def get_observations(
    event_type: str | None = None,
    source: str | None = None,
    limit: int = 100,
) -> list[dict]:
    limit = max(1, min(limit, 1000))

    query = """
        SELECT
            id,
            external_id,
            source,
            event_type,
            title,
            latitude,
            longitude,
            observed_at,
            severity,
            severity_label,
            properties_json,
            created_at
        FROM observations
        WHERE 1 = 1
    """

    parameters = []

    if event_type:
        query += " AND event_type = ?"
        parameters.append(event_type)

    if source:
        query += " AND source = ?"
        parameters.append(source)

    query += " ORDER BY observed_at DESC LIMIT ?"
    parameters.append(limit)

    with get_connection() as connection:
        rows = connection.execute(query, parameters).fetchall()

    results = []

    for row in rows:
        item = dict(row)
        item["properties"] = json.loads(item.pop("properties_json"))
        results.append(item)

    return results
