"""Application settings.

Defaults are the safe local mode: no LLM, mock ERP, synthetic data only.
Real values come from the repository-root ``.env`` (never committed).
The ``.env`` path is resolved from this file's location so the settings
load identically whether the process starts in the repo root or in
``apps/api``.
"""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_ROOT = Path(__file__).resolve().parents[3]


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
    jwt_secret: str = "dev-only-secret-change-me"
    jwt_expiry_hours: int = 8
    # Origins allowed to call the API from a browser (CORS). The web app
    # runs on :3000 locally; production sets this to the deployed web
    # origin(s), comma-separated, e.g. "https://app.example.com".
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
