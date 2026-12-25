from fastapi.testclient import TestClient

from ap_invoice.config import settings
from ap_invoice.main import app


def test_synthetic_review_api_contract():
    routes = {p.split("/research/")[1] for p in app.openapi()["paths"] if "/research/" in p}
    assert routes == {
        "batches/check",
        "batches",
        "batches/{batch_id}",
        "cases",
        "cases/{case_id}",
        "cases/{case_id}/receipts/check",
        "cases/{case_id}/refresh",
        "cases/{case_id}/notes",
        "cases/{case_id}/history",
    }


def test_research_defaults_off_and_denies_hosted(monkeypatch):
    client = TestClient(app)
    assert client.get("/api/v1/research/cases").status_code == 404
    monkeypatch.setattr(settings, "research_enabled", True)
    monkeypatch.setattr(settings, "database_url", "postgresql://localhost/ap_invoice_test")
    assert client.get("/api/v1/research/cases").status_code == 401
    for key, value in (
        ("app_env", "production"),
        ("auth_provider", "supabase"),
        ("database_url", "postgresql://localhost/ap_invoice_test?hostaddr=10.0.0.1"),
        ("database_url", "postgresql://example.invalid/ap_invoice_test"),
    ):
        with monkeypatch.context() as m:
            m.setattr(settings, key, value)
            assert client.get("/api/v1/research/cases").status_code == 404
