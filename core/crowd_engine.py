"""Deterministic crowd-risk assessment independent of AI providers and storage."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Iterable, Mapping


def _parse_timestamp(value: Any) -> datetime:
    """Parse an ISO-8601 timestamp; naive values are interpreted as UTC."""
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    else:
        raise ValueError("recorded_at must be an ISO-8601 string or datetime")

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def assess_zone(
    reading: Mapping[str, Any],
    *,
    now: datetime | None = None,
    max_age_seconds: int = 300,
) -> dict[str, Any]:
    """Assess one zone reading without making predictions or calling an LLM.

    Required fields: zone, estimated_count, max_capacity, recorded_at.
    Readings older than max_age_seconds and invalid readings return unknown risk.
    """
    zone = str(reading.get("zone", "Unknown"))
    result: dict[str, Any] = {
        "zone": zone,
        "data_status": "valid",
        "risk_level": "unknown",
        "occupancy_percentage": None,
        "estimated_count": reading.get("estimated_count"),
        "max_capacity": reading.get("max_capacity"),
        "age_seconds": None,
        "is_over_capacity": False,
        "reason": None,
    }

    count = reading.get("estimated_count")
    capacity = reading.get("max_capacity")
    if (
        isinstance(count, bool)
        or not isinstance(count, int)
        or count < 0
        or isinstance(capacity, bool)
        or not isinstance(capacity, int)
        or capacity <= 0
    ):
        result.update(data_status="invalid", reason="Count or capacity is invalid")
        return result

    try:
        recorded_at = _parse_timestamp(reading.get("recorded_at"))
    except (TypeError, ValueError, OverflowError):
        result.update(data_status="invalid", reason="Timestamp is missing or invalid")
        return result

    current_time = now or datetime.now(timezone.utc)
    if current_time.tzinfo is None:
        current_time = current_time.replace(tzinfo=timezone.utc)
    current_time = current_time.astimezone(timezone.utc)

    age_seconds = (current_time - recorded_at).total_seconds()
    result["age_seconds"] = round(age_seconds, 1)
    if age_seconds < 0:
        result.update(data_status="invalid", reason="Reading timestamp is in the future")
        return result
    if age_seconds > max_age_seconds:
        result.update(data_status="stale", reason="Reading exceeds the freshness limit")
        return result

    occupancy = (count / capacity) * 100
    if occupancy >= 95:
        risk = "critical"
    elif occupancy >= 80:
        risk = "high"
    elif occupancy >= 60:
        risk = "elevated"
    else:
        risk = "normal"

    result.update(
        risk_level=risk,
        occupancy_percentage=round(occupancy, 1),
        is_over_capacity=count > capacity,
        reason="Occupancy is above configured capacity" if count > capacity else None,
    )
    return result


def assess_snapshot(
    readings: Iterable[Mapping[str, Any]],
    *,
    now: datetime | None = None,
    max_age_seconds: int = 300,
) -> dict[str, Any]:
    """Assess a collection of zone readings and return a transparent summary."""
    zones = [
        assess_zone(item, now=now, max_age_seconds=max_age_seconds)
        for item in readings
    ]
    valid = [item for item in zones if item["data_status"] == "valid"]
    counts = {
        level: sum(1 for item in valid if item["risk_level"] == level)
        for level in ("normal", "elevated", "high", "critical")
    }
    return {
        "zones": zones,
        "summary": {
            "total_zones": len(zones),
            "valid_zones": len(valid),
            "stale_zones": sum(1 for item in zones if item["data_status"] == "stale"),
            "invalid_zones": sum(1 for item in zones if item["data_status"] == "invalid"),
            "risk_counts": counts,
            "overall_status": (
                "insufficient_data"
                if not valid
                else "critical"
                if counts["critical"]
                else "high"
                if counts["high"]
                else "elevated"
                if counts["elevated"]
                else "normal"
            ),
        },
        "is_complete": bool(zones) and len(valid) == len(zones),
        "disclaimer": (
            "Decision support based on supplied readings; not a substitute for "
            "on-site staff judgment or certified safety systems."
        ),
    }
