from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from news_automation.core.config import Settings, get_settings


def test_safe_defaults():
    s = Settings(_env_file=None)
    assert s.environment == "development"
    assert s.database_url == "sqlite:///data/app.db"
    assert s.publishing_enabled is False
    assert s.pexels_api_key is None
    assert s.pixabay_api_key is None
    assert s.dashboard_admin_token is None
    assert s.api_host == "127.0.0.1"  # not exposed on the network by default


def test_reads_environment_variables(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "test")
    monkeypatch.setenv("LOG_LEVEL", "debug")
    monkeypatch.setenv("API_PORT", "9001")
    monkeypatch.setenv("PEXELS_API_KEY", "pexels-test-value")
    s = Settings(_env_file=None)
    assert s.environment == "test"
    assert s.log_level == "DEBUG"
    assert s.api_port == 9001
    assert s.pexels_api_key.get_secret_value() == "pexels-test-value"


def test_reads_dotenv_file(tmp_path: Path):
    env_file = tmp_path / ".env"
    env_file.write_text("PIXABAY_API_KEY=pixabay-from-file\nOLLAMA_MODEL=mistral\n")
    s = Settings(_env_file=env_file)
    assert s.pixabay_api_key.get_secret_value() == "pixabay-from-file"
    assert s.ollama_model == "mistral"


def test_env_var_overrides_dotenv(tmp_path: Path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text("OLLAMA_MODEL=from-file\n")
    monkeypatch.setenv("OLLAMA_MODEL", "from-env")
    assert Settings(_env_file=env_file).ollama_model == "from-env"


def test_secrets_are_masked(monkeypatch):
    monkeypatch.setenv("PEXELS_API_KEY", "super-secret-key")
    monkeypatch.setenv("DASHBOARD_ADMIN_TOKEN", "admin-secret-token")
    s = Settings(_env_file=None)
    dumped = repr(s) + str(s) + s.model_dump_json()
    assert "super-secret-key" not in dumped
    assert "admin-secret-token" not in dumped


def test_blank_secret_means_unset(monkeypatch):
    monkeypatch.setenv("PEXELS_API_KEY", "   ")
    assert Settings(_env_file=None).pexels_api_key is None


def test_example_env_file_has_no_real_secrets():
    example = Path(__file__).resolve().parents[2] / ".env.example"
    s = Settings(_env_file=example)
    assert s.publishing_enabled is False
    assert s.pexels_api_key is None
    assert s.pixabay_api_key is None
    assert s.dashboard_admin_token is None
    assert s.youtube_client_secrets_file is None
    assert s.environment == "development"  # inline comment in the file is ignored


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("DATABASE_URL", "postgresql://user:pw@localhost/db"),
        ("ENVIRONMENT", "staging"),
        ("API_PORT", "70000"),
        ("LOG_LEVEL", "LOUD"),
    ],
)
def test_invalid_values_rejected(monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_get_settings_is_cached():
    assert get_settings() is get_settings()
