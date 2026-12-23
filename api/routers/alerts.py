"""Persisted deterministic crowd-alert listing."""

import psycopg
from fastapi import APIRouter, HTTPException, Query

from ..db import get_database_url, list_alerts

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("")
def get_alerts(limit: int = Query(default=100, ge=1, le=500)) -> dict:
    if get_database_url() is None:
        raise HTTPException(
            status_code=503,
            detail="DATABASE_URL is required to list persisted alerts",
        )
    try:
        items = list_alerts(limit=limit)
    except psycopg.Error as error:
        raise HTTPException(status_code=503, detail="Database is unavailable") from error
    return {"alerts": items}
