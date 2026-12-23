"""PostgreSQL connectivity and crowd-reading persistence."""

from __future__ import annotations

import os
from collections.abc import Sequence
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

import psycopg
from psycopg.rows import dict_row


def get_database_url() -> str | None:
    """Return a configured database URL, treating an empty value as unset."""
    return os.getenv("DATABASE_URL", "").strip() or None


def check_database() -> None:
    """Raise psycopg errors when the configured database cannot be reached."""
    database_url = get_database_url()
    if database_url is None:
        raise ValueError("DATABASE_URL is not configured")

    with psycopg.connect(database_url, connect_timeout=5) as connection:
        connection.execute("SELECT 1")


def persist_readings(readings: Sequence[dict[str, Any]]) -> dict[str, int]:
    """Insert persistable numeric/timestamp readings and report skipped inputs."""
    database_url = get_database_url()
    if database_url is None:
        raise ValueError("DATABASE_URL is not configured")

    rows = []
    for reading in readings:
        count = reading.get("estimated_count")
        capacity = reading.get("max_capacity")
        recorded_at = _parse_recorded_at(reading.get("recorded_at"))
        if (
            isinstance(count, bool)
            or not isinstance(count, int)
            or count < 0
            or isinstance(capacity, bool)
            or not isinstance(capacity, int)
            or capacity <= 0
            or recorded_at is None
        ):
            continue
        rows.append(
            (
                uuid4(),
                reading["zone"],
                count,
                capacity,
                recorded_at,
            )
        )
    with psycopg.connect(database_url, connect_timeout=5) as connection:
        if rows:
            with connection.cursor() as cursor:
                cursor.executemany(
                    """
                    INSERT INTO crowd_readings
                        (id, zone, estimated_count, max_capacity, recorded_at)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    rows,
                )
    return {
        "stored_readings": len(rows),
        "skipped_invalid_readings": len(readings) - len(rows),
    }


def _parse_recorded_at(value: Any) -> datetime | None:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    else:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def get_latest_readings() -> list[dict[str, Any]]:
    database_url = get_database_url()
    if database_url is None:
        raise ValueError("DATABASE_URL is not configured")
    with psycopg.connect(database_url, connect_timeout=5, row_factory=dict_row) as connection:
        return connection.execute(
            """
            SELECT DISTINCT ON (zone)
                zone, estimated_count, max_capacity, recorded_at
            FROM crowd_readings
            ORDER BY zone, recorded_at DESC, created_at DESC
            """
        ).fetchall()


def save_alerts(alerts: Sequence[dict[str, str]]) -> None:
    database_url = get_database_url()
    if database_url is None:
        raise ValueError("DATABASE_URL is not configured")
    now = datetime.now(timezone.utc)
    rows = [
        (
            uuid4(),
            alert["fingerprint"],
            alert["zone"],
            alert["severity"],
            alert["reason"],
            now,
            now,
        )
        for alert in alerts
    ]
    with psycopg.connect(database_url, connect_timeout=5) as connection:
        if rows:
            with connection.cursor() as cursor:
                cursor.executemany(
                    """
                    INSERT INTO crowd_alerts
                        (id, fingerprint, zone, severity, reason, first_seen_at, last_seen_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (fingerprint) DO UPDATE
                    SET last_seen_at = EXCLUDED.last_seen_at
                    """,
                    rows,
                )


def list_alerts(limit: int = 100) -> list[dict[str, Any]]:
    database_url = get_database_url()
    if database_url is None:
        raise ValueError("DATABASE_URL is not configured")
    with psycopg.connect(database_url, connect_timeout=5, row_factory=dict_row) as connection:
        return connection.execute(
            """
            SELECT zone, severity, reason, first_seen_at, last_seen_at
            FROM crowd_alerts
            ORDER BY last_seen_at DESC
            LIMIT %s
            """,
            (limit,),
        ).fetchall()


def create_incident(zone: str, severity: str, description: str) -> dict[str, Any]:
    database_url = get_database_url()
    if database_url is None:
        raise ValueError("DATABASE_URL is not configured")
    now = datetime.now(timezone.utc)
    with psycopg.connect(database_url, connect_timeout=5, row_factory=dict_row) as connection:
        return connection.execute(
            """
            INSERT INTO incidents
                (id, zone, severity, status, description, created_at, updated_at)
            VALUES (%s, %s, %s, 'open', %s, %s, %s)
            RETURNING id, zone, severity, status, description, created_at, updated_at, resolved_at
            """,
            (uuid4(), zone, severity, description, now, now),
        ).fetchone()


def list_incidents(
    *,
    zone: str | None = None,
    status: str | None = None,
    limit: int = 100,
) -> list[dict[str, Any]]:
    database_url = get_database_url()
    if database_url is None:
        raise ValueError("DATABASE_URL is not configured")
    clauses = []
    params: list[Any] = []
    if zone is not None:
        clauses.append("zone = %s")
        params.append(zone)
    if status is not None:
        clauses.append("status = %s")
        params.append(status)
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    params.append(limit)
    with psycopg.connect(database_url, connect_timeout=5, row_factory=dict_row) as connection:
        return connection.execute(
            f"""
            SELECT id, zone, severity, status, description, created_at, updated_at, resolved_at
            FROM incidents
            {where}
            ORDER BY created_at DESC
            LIMIT %s
            """,
            params,
        ).fetchall()


def resolve_incident(incident_id: Any) -> dict[str, Any] | None:
    database_url = get_database_url()
    if database_url is None:
        raise ValueError("DATABASE_URL is not configured")
    with psycopg.connect(database_url, connect_timeout=5, row_factory=dict_row) as connection:
        return connection.execute(
            """
            UPDATE incidents
            SET status = 'resolved',
                resolved_at = COALESCE(resolved_at, now()),
                updated_at = now()
            WHERE id = %s
            RETURNING id, zone, severity, status, description, created_at, updated_at, resolved_at
            """,
            (incident_id,),
        ).fetchone()
