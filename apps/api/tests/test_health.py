"""Health endpoint tests — scaffold proof that the API boots in safe mode."""

from fastapi.testclient import TestClient

from ap_invoice.main import app

client = TestClient(app)


def test_health_ok_and_llm_none() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "ap-invoice-api"
    # Safe local default: deterministic decisions must not depend on an LLM.
    assert body["llm_provider"] == "none"
    assert body["erp_adapter"] == "mock"
