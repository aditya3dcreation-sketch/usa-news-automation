"""Health-check endpoint. Exposes no secrets or configuration values."""

from __future__ import annotations

from fastapi import APIRouter, Request, Response, status

from news_automation import __version__
from news_automation.storage.database import check_connection

router = APIRouter(tags=["health"])


@router.get("/health")
def health(request: Request, response: Response) -> dict[str, str]:
    db_ok = check_connection(request.app.state.engine)
    if not db_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return {
        "status": "ok" if db_ok else "degraded",
        "database": "ok" if db_ok else "unavailable",
        "version": __version__,
    }
