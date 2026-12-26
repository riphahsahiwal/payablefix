from fastapi.testclient import TestClient

from ap_invoice.config import settings
from ap_invoice.main import app


def test_explicit_cutoff_and_time_zone():
    import pytest
    from pydantic import ValidationError

    from ap_invoice.api.research import Receipts

    body = {"version": 1, "receipts": "synthetic"}
    for value in (None, "12/31/2020", "2026-12-01T10:00", 1234, "2026-11-31T10:00:00Z"):
        with pytest.raises(ValidationError):
            Receipts.model_validate({**body, "as_of": value})
    local = Receipts.model_validate({**body, "as_of": "2026-12-01T10:00:00+05:00"})
    utc = Receipts.model_validate({**body, "as_of": "2026-12-01T05:00:00Z"})
    assert local.as_of == utc.as_of == "2026-12-01T05:00:00+00:00"


def test_synthetic_review_api_contract():
    routes = {p.split("/research/")[1] for p in app.openapi()["paths"] if "/research/" in p}
    assert set(app.openapi()["paths"]["/api/v1/research/accounting"]) == {"get", "post"}
    assert set(app.openapi()["paths"]["/api/v1/research/accounting/export"]) == {"post"}
    assert routes == {
        "accounting",
        "accounting/export",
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
    path = "/api/v1/research/accounting"
    assert client.get(path).status_code == 404
    assert client.post(path, json={}).status_code == 404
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
            assert client.post(path + "/export", json={}).status_code == 404
            assert client.get(path).status_code == 404
            assert client.post(path, json={}).status_code == 404
            assert client.get("/api/v1/research/cases").status_code == 404
