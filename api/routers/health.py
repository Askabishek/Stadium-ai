"""Health check routes."""

import psycopg
from fastapi import APIRouter, HTTPException

from ..db import check_database, get_database_url

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/db")
def database_health() -> dict[str, str]:
    if get_database_url() is None:
        return {"status": "not_configured"}

    try:
        check_database()
    except psycopg.Error as error:
        raise HTTPException(
            status_code=503,
            detail="Database is unavailable",
        ) from error
    except ValueError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    return {"status": "ok"}
