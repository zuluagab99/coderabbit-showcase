"""FastAPI application entrypoint."""

from __future__ import annotations

from fastapi import FastAPI

from app import __version__
from app.routers import admin, files, health, orders


def create_app() -> FastAPI:
    app = FastAPI(title="Order Service", version=__version__)
    app.include_router(health.router)
    app.include_router(orders.router)
    app.include_router(files.router)
    app.include_router(admin.router)
    return app


app = create_app()
# something