"""FastAPI entry point (Phase 0 scaffold).

Only ``GET /health`` exists so far. It proves the toolchain works and
advertises the safe local mode (``LLM_PROVIDER=none``, mock ERP). It does
not claim the database, matching engine or any product feature is ready.
"""

from fastapi import FastAPI

from ap_invoice.config import settings

app = FastAPI(title="AP Invoice Exception Agent API", version="0.1.0-scaffold")


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness probe: service up, LLM mode and ERP adapter in effect."""
    return {
        "status": "ok",
        "service": "ap-invoice-api",
        "llm_provider": settings.llm_provider,
        "erp_adapter": settings.erp_adapter,
        "schema_version": "v1-not-applied",
    }
