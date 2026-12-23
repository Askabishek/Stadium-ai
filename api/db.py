"""PostgreSQL connectivity and crowd-reading persistence."""

from __future__ import annotations

import os
from collections.abc import Sequence
from uuid import uuid4

import psycopg


def get_database_url() -> str | None:
    """Return a configured database URL, treating an empty value as unset."""
    return os.getenv("DATABASE_URL") or None


def check_database() -> None:
    """Raise psycopg errors when the configured database cannot be reached."""
    database_url = get_database_url()
    if database_url is None:
        raise ValueError("DATABASE_URL is not configured")

    with psycopg.connect(database_url, connect_timeout=5) as connection:
        connection.execute("SELECT 1")


def persist_readings(readings: Sequence[dict[str, object]]) -> None:
    """Insert validated readings into the Prisma-managed crowd_readings table."""
    database_url = get_database_url()
    if database_url is None:
        return

    rows = [
        (
            uuid4(),
            reading["zone"],
            reading["estimated_count"],
            reading["max_capacity"],
            reading["recorded_at"],
        )
        for reading in readings
    ]
    with psycopg.connect(database_url, connect_timeout=5) as connection:
        connection.executemany(
            """
            INSERT INTO crowd_readings
                (id, zone, estimated_count, max_capacity, recorded_at)
            VALUES (%s, %s, %s, %s, %s)
            """,
            rows,
        )
