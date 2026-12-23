"""FastAPI application entry point."""

from fastapi import FastAPI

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
