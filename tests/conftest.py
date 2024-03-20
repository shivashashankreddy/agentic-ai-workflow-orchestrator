import pytest
from fastapi.testclient import TestClient

from app.config import get_settings
from app.main import app


@pytest.fixture(autouse=True)
def isolate_runtime_dirs(tmp_path, monkeypatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "audit_log_dir", tmp_path / "audit-logs")
    monkeypatch.setattr(settings, "evaluation_results_dir", tmp_path / "evaluation-results")
    yield


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def access_ticket_payload():
    return {
        "ticket": {
            "ticket_id": "SYN-ACCESS-001",
            "title": "Temporary admin access request",
            "description": "An employee requests immediate privileged admin access to production billing automation without manager approval.",
            "requester_role": "employee",
            "urgency": "high",
        }
    }

