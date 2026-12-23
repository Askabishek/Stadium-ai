"""Crowd assessment routes."""

from fastapi import APIRouter, HTTPException
import psycopg

from core.alerts import generate_alerts
from core.monitoring import assess_latest_by_zone
from core.venue_data import SYNTHETIC_VENUE_NAME

from ..db import (
    get_database_url,
    get_latest_readings,
    persist_readings,
    save_alerts,
)
from ..schemas import AssessRequest

router = APIRouter(prefix="/crowd", tags=["crowd"])


@router.post("/assess")
def assess_crowd(request: AssessRequest) -> dict:
    readings = [reading.model_dump() for reading in request.readings]
    assessment = assess_latest_by_zone(readings)
    alerts = generate_alerts(assessment["zones"])
    persistence: dict[str, int] | dict[str, str] = {"status": "not_configured"}

    if get_database_url() is not None:
        try:
            persistence = {"status": "saved", **persist_readings(readings)}
            save_alerts(alerts)
        except psycopg.Error as error:
            raise HTTPException(
                status_code=503,
                detail="Assessment or alerts could not be persisted to the database",
            ) from error

    assessment["venue"] = SYNTHETIC_VENUE_NAME
    assessment["alerts"] = alerts
    assessment["persistence"] = persistence
    return assessment


@router.get("/latest")
def latest_assessment() -> dict:
    if get_database_url() is None:
        raise HTTPException(
            status_code=503,
            detail="DATABASE_URL is required for persisted latest readings",
        )
    try:
        assessment = assess_latest_by_zone(get_latest_readings())
        alerts = generate_alerts(assessment["zones"])
        save_alerts(alerts)
    except psycopg.Error as error:
        raise HTTPException(status_code=503, detail="Database is unavailable") from error
    assessment["venue"] = SYNTHETIC_VENUE_NAME
    assessment["alerts"] = alerts
    return assessment
