"""AP Invoice Exception Agent — FastAPI backend (Phase 0 scaffold).

Scaffold only: a health endpoint and the pure money helpers. No product
matching, extraction, approval or ERP logic lives here yet (PLAN.md Phase 1+).
"""

from ap_invoice.main import app

__all__ = ["app"]
