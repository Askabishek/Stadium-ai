"""Crowd assessment routes."""

from fastapi import APIRouter, HTTPException
import psycopg

from core.crowd_engine import assess_snapshot

from ..db import get_database_url, persist_readings
from ..schemas import AssessRequest

router = APIRouter(prefix="/crowd", tags=["crowd"])


@router.post("/assess")
def assess_crowd(request: AssessRequest) -> dict:
    readings = [reading.model_dump() for reading in request.readings]
    assessment = assess_snapshot(readings)

    if get_database_url() is not None:
        try:
            persist_readings(readings)
        except psycopg.Error as error:
            raise HTTPException(
                status_code=503,
                detail="Crowd assessment could not be persisted to the database",
            ) from error

    return assessment
