"""Deterministic and deduplicated alerts for crowd assessments."""

from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
from typing import Any, Mapping, Sequence


def generate_alerts(
    zones: Sequence[Mapping[str, Any]],
    *,
    now: datetime | None = None,
) -> list[dict[str, str]]:
    timestamp = now or datetime.now(timezone.utc)
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)
    timestamp_text = timestamp.astimezone(timezone.utc).isoformat()
    alerts: dict[str, dict[str, str]] = {}

    for item in zones:
        status = item["data_status"]
        risk = item["risk_level"]
        if status == "missing":
            severity, reason = "warning", "No reading is available for this monitored zone."
        elif status == "stale":
            severity, reason = "warning", "The latest reading is older than five minutes."
        elif status == "invalid":
            severity, reason = "warning", str(item.get("reason") or "The latest reading is invalid.")
        elif risk == "elevated":
            severity, reason = "warning", "Occupancy meets the existing 60% elevated-risk threshold."
        elif risk == "high":
            severity, reason = "high", "Occupancy meets the existing 80% high-risk threshold."
        elif risk == "critical":
            severity, reason = "critical", "Occupancy meets the existing 95% critical-risk threshold."
        else:
            continue

        zone = str(item["zone"])
        fingerprint = sha256(f"{zone}|{severity}|{reason}".encode()).hexdigest()
        alerts.setdefault(
            fingerprint,
            {
                "zone": zone,
                "severity": severity,
                "reason": reason,
                "timestamp": timestamp_text,
                "fingerprint": fingerprint,
            },
        )
    return list(alerts.values())
