"""Latest-per-zone crowd assessment helpers."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Mapping, Sequence

from .crowd_engine import assess_zone
from .venue_data import MONITORED_ZONES

RISK_LEVELS = ("normal", "elevated", "high", "critical")


def _reading_time(value: Any) -> datetime | None:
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


def assess_latest_by_zone(
    readings: Sequence[Mapping[str, Any]],
    *,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Assess one latest reading per zone and explicitly mark missing zones."""
    zones = set(MONITORED_ZONES)
    latest: dict[str, Mapping[str, Any]] = {}
    latest_times: dict[str, datetime] = {}
    unranked: dict[str, Mapping[str, Any]] = {}

    for reading in readings:
        zone_value = reading.get("zone")
        if not isinstance(zone_value, str) or not zone_value.strip():
            continue
        zone = zone_value.strip()
        zones.add(zone)
        recorded_at = _reading_time(reading.get("recorded_at"))
        if recorded_at is None:
            unranked[zone] = reading
            continue
        if zone not in latest_times or recorded_at >= latest_times[zone]:
            latest[zone] = reading
            latest_times[zone] = recorded_at

    assessed: list[dict[str, Any]] = []
    current_time = now or datetime.now(timezone.utc)
    if current_time.tzinfo is None:
        current_time = current_time.replace(tzinfo=timezone.utc)

    for zone in sorted(zones):
        if zone in unranked:
            # An undated input cannot be safely ordered against dated readings.
            assessed.append(assess_zone(unranked[zone], now=current_time))
        elif zone in latest:
            assessed.append(assess_zone(latest[zone], now=current_time))
        else:
            assessed.append(
                {
                    "zone": zone,
                    "data_status": "missing",
                    "risk_level": "unknown",
                    "occupancy_percentage": None,
                    "estimated_count": None,
                    "max_capacity": None,
                    "age_seconds": None,
                    "is_over_capacity": False,
                    "reason": "No reading received for this monitored zone",
                }
            )

    valid = [item for item in assessed if item["data_status"] == "valid"]
    risk_counts = {
        level: sum(item["risk_level"] == level for item in valid)
        for level in RISK_LEVELS
    }
    return {
        "zones": assessed,
        "summary": {
            "total_zones": len(assessed),
            "valid_zones": len(valid),
            "stale_zones": sum(item["data_status"] == "stale" for item in assessed),
            "missing_zones": sum(item["data_status"] == "missing" for item in assessed),
            "invalid_zones": sum(item["data_status"] == "invalid" for item in assessed),
            "risk_counts": risk_counts,
            "overall_status": (
                "insufficient_data"
                if not valid
                else "critical"
                if risk_counts["critical"]
                else "high"
                if risk_counts["high"]
                else "elevated"
                if risk_counts["elevated"]
                else "normal"
            ),
        },
        "is_complete": bool(assessed) and len(valid) == len(assessed),
        "disclaimer": (
            "Decision support for synthetic example data; not a substitute for "
            "on-site staff judgment or a certified emergency routing system."
        ),
    }
