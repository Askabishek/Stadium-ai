"""FastAPI application entry point."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from .routers import alerts, crowd, health, incidents, routes

app = FastAPI(
    title="StadiumAI API",
    version="1.1.0",
    description=(
        "Decision-support API using deterministic rules and clearly labelled "
        "synthetic venue data; not a certified emergency system."
    ),
)
app.include_router(health.router)
app.include_router(crowd.router)
app.include_router(alerts.router)
app.include_router(incidents.router)
app.include_router(routes.router)


@app.get("/dashboard", include_in_schema=False)
def dashboard() -> FileResponse:
    """Serve the same-origin operations dashboard."""
    return FileResponse(Path(__file__).with_name("dashboard.html"), media_type="text/html")
