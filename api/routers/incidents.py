"""Database-backed incident tracking routes."""

from typing import Literal
from uuid import UUID

import psycopg
from fastapi import APIRouter, HTTPException, Query

from ..db import create_incident, get_database_url, list_incidents, resolve_incident
from ..schemas import IncidentCreate

router = APIRouter(prefix="/incidents", tags=["incidents"])


def _require_database() -> None:
    if get_database_url() is None:
        raise HTTPException(
            status_code=503,
            detail="DATABASE_URL is required for incident tracking",
        )


@router.post("", status_code=201)
def post_incident(request: IncidentCreate) -> dict:
    _require_database()
    try:
        incident = create_incident(
            request.zone,
            request.severity,
            request.description,
        )
    except psycopg.Error as error:
        raise HTTPException(status_code=503, detail="Database is unavailable") from error
    return {"incident": incident}


@router.get("")
def get_incidents(
    zone: str | None = None,
    status: Literal["open", "resolved"] | None = None,
    limit: int = Query(default=100, ge=1, le=500),
) -> dict:
    _require_database()
    try:
        incidents = list_incidents(zone=zone, status=status, limit=limit)
    except psycopg.Error as error:
        raise HTTPException(status_code=503, detail="Database is unavailable") from error
    return {"incidents": incidents}


@router.patch("/{incident_id}/resolve")
def patch_resolve_incident(incident_id: UUID) -> dict:
    _require_database()
    try:
        incident = resolve_incident(incident_id)
    except psycopg.Error as error:
        raise HTTPException(status_code=503, detail="Database is unavailable") from error
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    return {"incident": incident}
