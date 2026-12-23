"""FastAPI application entry point."""

from fastapi import FastAPI

from .routers import crowd, health

app = FastAPI(title="StadiumAI API", version="1.0.0")
app.include_router(health.router)
app.include_router(crowd.router)
