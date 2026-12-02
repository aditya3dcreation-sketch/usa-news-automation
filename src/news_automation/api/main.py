"""FastAPI application factory.

Run locally:  uvicorn news_automation.api.main:app --app-dir src
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from news_automation import __version__
from news_automation.api.routes import health
from news_automation.core.config import Settings, get_settings
from news_automation.storage.database import create_db_engine, init_db, make_session_factory


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        engine = create_db_engine(settings.database_url)
        init_db(engine)
        app.state.engine = engine
        app.state.session_factory = make_session_factory(engine)
        try:
            yield
        finally:
            engine.dispose()

    is_prod = settings.environment == "production"
    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        lifespan=lifespan,
        # Interactive docs are handy locally but not exposed in production.
        docs_url=None if is_prod else "/docs",
        redoc_url=None,
        openapi_url=None if is_prod else "/openapi.json",
    )
    app.state.settings = settings
    app.include_router(health.router)
    return app


def __getattr__(name: str) -> FastAPI:
    # Lazily build ``app`` for uvicorn so importing this module has no side effects.
    if name == "app":
        return create_app()
    raise AttributeError(name)
