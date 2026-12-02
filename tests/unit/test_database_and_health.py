from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from news_automation.api.main import create_app
from news_automation.core.config import Settings
from news_automation.storage.database import check_connection, create_db_engine


def test_engine_creates_parent_folder(tmp_path):
    db_file = tmp_path / "nested" / "dir" / "app.db"
    engine = create_db_engine(f"sqlite:///{db_file}")
    assert check_connection(engine)
    assert db_file.parent.is_dir()
    engine.dispose()


def test_engine_rejects_non_sqlite():
    with pytest.raises(ValueError):
        create_db_engine("postgresql://localhost/db")


def test_health_endpoint(db_url):
    app = create_app(Settings(_env_file=None, database_url=db_url))
    with TestClient(app) as client:
        resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"
    assert set(body) == {"status", "database", "version"}  # no config or secrets leaked


def test_health_reports_database_failure(db_url, monkeypatch):
    from news_automation.api.routes import health

    monkeypatch.setattr(health, "check_connection", lambda _engine: False)
    app = create_app(Settings(_env_file=None, database_url=db_url))
    with TestClient(app) as client:
        resp = client.get("/health")
    assert resp.status_code == 503
    assert resp.json()["database"] == "unavailable"


def test_docs_hidden_in_production(db_url):
    app = create_app(Settings(_env_file=None, database_url=db_url, environment="production"))
    with TestClient(app) as client:
        assert client.get("/docs").status_code == 404
        assert client.get("/openapi.json").status_code == 404
