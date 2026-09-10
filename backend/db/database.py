from pathlib import Path
import sqlite3

DATABASE_PATH = Path(__file__).resolve().parents[2] / "data" / "nexus.db"

DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS observations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                external_id TEXT NOT NULL,
                source TEXT NOT NULL,
                event_type TEXT NOT NULL,
                title TEXT NOT NULL,
                latitude REAL,
                longitude REAL,
                observed_at TEXT,
                severity REAL NOT NULL DEFAULT 0,
                severity_label TEXT NOT NULL DEFAULT 'info',
                properties_json TEXT NOT NULL DEFAULT '{}',
                raw_json TEXT NOT NULL DEFAULT '{}',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(source, external_id)
            )
            """
        )

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_observations_event_type
            ON observations(event_type)
            """
        )

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_observations_observed_at
            ON observations(observed_at)
            """
        )

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_observations_source
            ON observations(source)
            """
        )

        connection.commit()
