"""Tests for the deterministic crowd-risk engine."""

from datetime import datetime, timedelta, timezone

from core.crowd_engine import assess_snapshot, assess_zone


NOW = datetime(2026, 12, 23, 12, 0, tzinfo=timezone.utc)


def reading(count=50, capacity=100, recorded_at=None, zone="North"):
    return {
        "zone": zone,
        "estimated_count": count,
        "max_capacity": capacity,
        "recorded_at": recorded_at or NOW.isoformat(),
    }


def test_occupancy_thresholds_are_deterministic():
    assert assess_zone(reading(59), now=NOW)["risk_level"] == "normal"
    assert assess_zone(reading(60), now=NOW)["risk_level"] == "elevated"
    assert assess_zone(reading(80), now=NOW)["risk_level"] == "high"
    assert assess_zone(reading(95), now=NOW)["risk_level"] == "critical"


def test_over_capacity_is_reported_without_clamping():
    result = assess_zone(reading(120, 100), now=NOW)
    assert result["occupancy_percentage"] == 120.0
    assert result["is_over_capacity"] is True
    assert result["risk_level"] == "critical"


def test_stale_reading_is_unknown_not_normal():
    old = (NOW - timedelta(seconds=301)).isoformat()
    result = assess_zone(reading(recorded_at=old), now=NOW)
    assert result["data_status"] == "stale"
    assert result["risk_level"] == "unknown"
    assert result["occupancy_percentage"] is None


def test_future_timestamp_is_invalid():
    future = (NOW + timedelta(seconds=1)).isoformat()
    result = assess_zone(reading(recorded_at=future), now=NOW)
    assert result["data_status"] == "invalid"
    assert result["risk_level"] == "unknown"


def test_invalid_counts_and_capacity_are_rejected():
    assert assess_zone(reading(-1), now=NOW)["data_status"] == "invalid"
    assert assess_zone(reading(10, 0), now=NOW)["data_status"] == "invalid"
    assert assess_zone(reading(True, 100), now=NOW)["data_status"] == "invalid"


def test_snapshot_reports_partial_data_and_highest_valid_risk():
    snapshot = assess_snapshot(
        [
            reading(20, zone="North"),
            reading(85, zone="South"),
            reading(50, recorded_at=(NOW - timedelta(hours=1)).isoformat(), zone="East"),
        ],
        now=NOW,
    )
    summary = snapshot["summary"]
    assert summary["total_zones"] == 3
    assert summary["valid_zones"] == 2
    assert summary["stale_zones"] == 1
    assert summary["overall_status"] == "high"
    assert snapshot["is_complete"] is False


def test_empty_snapshot_has_insufficient_data():
    snapshot = assess_snapshot([], now=NOW)
    assert snapshot["summary"]["overall_status"] == "insufficient_data"
    assert snapshot["is_complete"] is False
