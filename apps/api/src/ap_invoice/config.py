"""Application settings.

Defaults are the safe local mode: no LLM, mock ERP, synthetic data only.
Real values come from the repository-root ``.env`` (never committed).
The ``.env`` path is resolved from this file's location so the settings
load identically whether the process starts in the repo root or in
``apps/api``.
"""

from pathlib import Path

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_ROOT = Path(__file__).resolve().parents[3]

# The dev JWT secret is public knowledge (it ships in this repo's
# history and docs). Any non-dev environment must supply its own.
_DEFAULT_JWT_SECRET = "dev-only-secret-change-me"


class Settings(BaseSettings):
    """Settings loaded from environment / ``.env``."""

    model_config = SettingsConfigDict(env_file=_ROOT / ".env", extra="ignore")

    app_env: str = "dev"
    llm_provider: str = "none"
    erp_adapter: str = "mock"
    supabase_url: str = "http://127.0.0.1:54321"
    database_url: str = "postgresql://postgres:postgres@127.0.0.1:5432/ap_invoice_dev"
    storage_bucket: str = "invoice-originals"
    storage_dir: str = str(_ROOT / "storage" / "invoice-originals")
    jwt_secret: str = _DEFAULT_JWT_SECRET
    jwt_expiry_hours: int = 8
    # OCR engine for scanned PDFs / images. "rapidocr" (default) runs the
    # PP-OCR models locally via ONNX Runtime (rapidocr-onnxruntime).
    # "tesseract" runs the system tesseract binary (apt tesseract-ocr);
    # measured 2026-11-15 on the same 9 scans as RapidOCR it matched or
    # beat it (lines 16/16 vs 15/16, fields 27/36 both) at ~2.6 s/page
    # vs ~10.2 s/page and 148 MB vs 652-693 MB peak RSS — the lightest
    # engine and the only one that fits a 512 MB host alongside the API.
    # "paddleocr" runs the real PaddleOCR package where PaddlePaddle
    # works; "text_layer" disables OCR (scanned docs go to manual entry).
    # The engine only supplies text + word boxes + scores; the same
    # deterministic parser and matching rules apply, and low OCR scores
    # cap field confidence so uncertain fields force human review.
    ocr_engine: str = "rapidocr"
    # runs on :3000 locally; production sets this to the deployed web
    # origin(s), comma-separated, e.g. "https://app.example.com".
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @model_validator(mode="after")
    def _require_production_jwt_secret(self) -> "Settings":
        """Fail closed: a hosted environment must never run on the
        public dev JWT secret (anyone who knows it can forge tokens
        for any user). The check runs at import, so the process exits
        before serving a single request."""
        if self.app_env.strip().lower() in ("production", "staging", "pilot"):
            if self.jwt_secret == _DEFAULT_JWT_SECRET:
                raise ValueError(
                    "JWT_SECRET is the default dev value; set a strong "
                    "random secret before running outside dev."
                )
            if len(self.jwt_secret.encode("utf-8")) < 32:
                raise ValueError(
                    "JWT_SECRET must be at least 32 bytes outside dev."
                )
        return self


settings = Settings()
