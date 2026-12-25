"""Application settings.

Defaults are the safe local mode: no LLM, mock ERP, synthetic data only.
Real values come from the repository-root ``.env`` (never committed).
The ``.env`` path is resolved from this file's location so the settings
load identically whether the process starts in the repo root or in
``apps/api``.
"""

import os
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _find_project_root(config_file: Path) -> Path:
    """Resolve the project root from this file's location, in either
    layout the code ships in.

    * Repository layout — config.py at
      ``<root>/apps/api/src/ap_invoice/config.py``: the root is the
      nearest ancestor containing ``apps/api/pyproject.toml``.
    * Installed / Docker layout — config.py at
      ``<home>/src/ap_invoice/config.py`` (the production image uses
      ``/app``): the root is the directory holding the ``src`` tree.

    The previous code used a fixed ``parents[4]``, which is only
    correct in the repository layout. In the Docker image the path
    has only four ancestors, so the import itself raised
    ``IndexError`` and the service could not start at all (RC-2
    deploy failure, 2026-11-20). A fixed index could also silently
    load a ``.env`` from an unrelated parent directory; this search
    only ever returns a directory positively identified as the
    project root or the app home — never an ancestor above it — and
    never raises.
    """
    here = config_file.resolve()
    for ancestor in here.parents:
        if (ancestor / "apps" / "api" / "pyproject.toml").is_file():
            return ancestor
    for ancestor in here.parents:
        if ancestor / "src" / "ap_invoice" == here.parent:
            return ancestor
    # Last resort (the file is not under a recognisable layout):
    # the installation root, one level above the package tree.
    return here.parent.parent


# This file lives at apps/api/src/ap_invoice/config.py in the repo
# and at /app/src/ap_invoice/config.py in the production image.
# The old fixed parents[4] resolved to apps/ instead of the repo
# root before that (parents[3]), so every local server silently ran
# on the built-in defaults — including the superuser DATABASE_URL —
# and never read the repo-root .env. The finder above resolves the
# root for both layouts; see test_config.py.
_ROOT = _find_project_root(Path(__file__))

# The dev JWT secret is public knowledge (it ships in this repo's
# history and docs). Any non-dev environment must supply its own.
_DEFAULT_JWT_SECRET = "dev-only-secret-change-me"

FINANCIAL_HOLD_MESSAGE = (
    "Approvals, rejections and ERP posting are on hold. Invoice review is available."
)

# The built-in DATABASE_URL default is the Postgres SUPERUSER DSN.
# It exists only so a bare Settings() works in a REPL. A server must
# never silently run on it: the superuser bypasses RLS, which is the
# exact hole the restricted ap_invoice_app role exists to close.
# See _refuse_silent_superuser_default below.
_DEFAULT_DATABASE_URL = "postgresql://postgres:postgres@127.0.0.1:5432/ap_invoice_dev"


class Settings(BaseSettings):
    """Settings loaded from environment / ``.env``."""

    model_config = SettingsConfigDict(env_file=_ROOT / ".env", extra="ignore")

    app_env: str = "dev"
    research_enabled: bool = False
    financial_action_hold: bool = False
    # Application log level (INFO default; DEBUG for local diagnosis).
    # Logs are single-line JSON on stdout; see ap_invoice/logging.py
    # for what is never logged (credentials, money, vendor data).
    log_level: str = "INFO"
    llm_provider: str = "none"
    groq_api_key: SecretStr = Field(default=SecretStr(""), repr=False, exclude=True)
    llm_daily_call_cap: int = Field(default=100, ge=0)
    erp_adapter: str = "mock"
    # ERP adapter timeouts (seconds per attempt; ADAPTER_CONTRACT §5
    # proposed defaults: connect 5 s, read 30 s). The mock adapter
    # makes no network call, so it ignores them; a real adapter MUST
    # honor them and surface a timeout as a transient ERPAdapterError
    # (ERP_TIMEOUT) — never silently retry inside the request.
    erp_connect_timeout_seconds: float = 5.0
    erp_read_timeout_seconds: float = 30.0
    supabase_url: str = "http://127.0.0.1:54321"
    # Who issues access tokens: "stub" (local dev/test only — the
    # password login in api/auth.py) or "supabase" (hosted). Hosted
    # environments must use "supabase" (enforced below); the stub is
    # never accepted there, so the dev JWT secret is harmless there.
    auth_provider: str = "stub"
    # Legacy Supabase projects sign HS256 with this secret; current
    # projects sign ES256 and need no secret (keys come from the JWKS).
    # Empty means HS256 is not configured — HS256 tokens fail closed.
    supabase_jwt_secret: str = ""
    database_url: str = _DEFAULT_DATABASE_URL
    storage_bucket: str = "invoice-originals"
    # Invoice-original storage backend: "local" (dev/E2E default — the
    # file lands under storage_dir) or "supabase" (the same bytes are
    # uploaded to the private STORAGE_BUCKET under a tenant-scoped key;
    # see ap_invoice/storage.py). The supabase backend needs the
    # service role key below — server-side Storage calls only, never
    # shipped to the browser.
    storage_backend: str = "local"
    supabase_service_role_key: str = ""
    storage_dir: str = str(_ROOT / "storage" / "invoice-originals")
    jwt_secret: str = _DEFAULT_JWT_SECRET
    # Stub-provider access-token lifetime, 1 h — the same as the
    # Supabase access-token lifetime the hosted deployment uses, so a
    # stolen stub token is worth at most an hour (Phase 6: was 8 h).
    # The stub has no refresh flow: after expiry the user signs in
    # again. Supabase mode ignores this (GoTrue manages its own
    # 1 h access tokens + rotating refresh tokens).
    jwt_expiry_hours: int = 1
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
    # Tesseract page-segmentation mode (C-11(d) tuning knob). Default 6
    # (uniform text block) is the measured value from the 2026-11-15
    # comparison; no other PSM has eval evidence behind it, so tuning
    # to another value is a future eval run, not a config guess.
    tesseract_psm: int = 6
    # runs on :3000 locally; production sets this to the deployed web
    # origin(s), comma-separated, e.g. "https://app.example.com".
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    @property
    def financial_actions_held(self) -> bool:
        """FR-05. An environment flag can only tighten the local demo policy."""
        if (
            self.financial_action_hold
            or self.app_env.strip().lower() not in {"dev", "test"}
            or self.auth_provider != "stub"
            or self.storage_backend != "local"
            or self.erp_adapter != "mock"
        ):
            return True
        # A missing APP_ENV must not enable actions against a hosted database.
        # libpq query parameters can override the hostname in the URL.
        try:
            db = urlsplit(self.database_url)
            return (
                db.scheme not in {"postgres", "postgresql"}
                or db.port == 0  # Reading .port also rejects invalid and oversized ports.
                or bool(db.fragment)
                or db.hostname not in {"localhost", "127.0.0.1", "::1", "host.docker.internal"}
                or bool(
                    {"host", "hostaddr", "service"}
                    & parse_qs(db.query, keep_blank_values=True).keys()
                )
            )
        except ValueError:
            return True

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @model_validator(mode="after")
    def _refuse_silent_superuser_default(self) -> "Settings":
        """Missing configuration must never silently select a superuser
        connection.

        The built-in DATABASE_URL default is the Postgres superuser
        DSN, and the superuser bypasses RLS — so a server that starts
        on it runs with no tenant isolation at all, while looking
        healthy. That is exactly what happened before the _ROOT fix:
        no .env was ever read, so every local/E2E server ran as the
        superuser. Refuse to start when the default is in effect AND
        neither a repository-root .env nor a DATABASE_URL environment
        variable supplied a value. An explicitly configured superuser
        DSN (in .env or the environment — e.g. CI's test DSN, which
        the test harness needs for migrations) is allowed: it is a
        deliberate choice, not a silent default.
        """
        if (
            self.database_url == _DEFAULT_DATABASE_URL
            and "DATABASE_URL" not in os.environ
            and not (_ROOT / ".env").is_file()
        ):
            raise ValueError(
                "DATABASE_URL is the built-in superuser default and no "
                "repository-root .env file or DATABASE_URL environment "
                "variable was found. Create the .env (copy .env.example) "
                "with the restricted ap_invoice_app DATABASE_URL, or set "
                "DATABASE_URL in the environment. The server will not "
                "silently connect as the Postgres superuser."
            )
        return self

    @model_validator(mode="after")
    def _require_production_jwt_secret(self) -> "Settings":
        """Fail closed at startup, before serving a single request.

        * The stub provider is dev/test only: a hosted environment
          must use Supabase Auth. (The old stub-secret guard is kept
          first, so a hosted run on the public dev secret still fails
          with the original message.)
        * A hosted Supabase run must point at a real project URL.
        * In dev the default stub secret is allowed, as before.
        """
        hosted = self.app_env.strip().lower() in (
            "production",
            "prod",  # alias: the value a blueprint author writes first.
            "staging",
            "pilot",
        )
        if self.auth_provider not in ("stub", "supabase"):
            raise ValueError("AUTH_PROVIDER must be 'stub' (dev/test only) or 'supabase'.")
        if self.auth_provider == "stub" and hosted:
            if self.jwt_secret == _DEFAULT_JWT_SECRET:
                raise ValueError(
                    "JWT_SECRET is the default dev value; set a strong "
                    "random secret before running outside dev."
                )
            if len(self.jwt_secret.encode("utf-8")) < 32:
                raise ValueError("JWT_SECRET must be at least 32 bytes outside dev.")
            raise ValueError(
                "AUTH_PROVIDER must be 'supabase' outside dev: the local "
                "JWT stub is not accepted in hosted environments."
            )
        if hosted and self.auth_provider == "supabase":
            url = self.supabase_url.strip().rstrip("/")
            if not url or url in (
                "http://127.0.0.1:54321",
                "http://localhost:54321",
            ):
                raise ValueError("SUPABASE_URL must point at a real Supabase project outside dev.")
        return self

    @model_validator(mode="after")
    def _validate_storage_backend(self) -> "Settings":
        """Fail closed at startup on a misconfigured storage backend.

        The Supabase backend needs the service role key and a real
        project URL; without either, the first upload would fail
        mid-request and leave the caller guessing why.
        """
        if self.storage_backend not in ("local", "supabase"):
            raise ValueError("STORAGE_BACKEND must be 'local' or 'supabase'.")
        if self.storage_backend == "supabase":
            if not self.supabase_service_role_key:
                raise ValueError(
                    "SUPABASE_SERVICE_ROLE_KEY is required when STORAGE_BACKEND=supabase."
                )
            url = self.supabase_url.strip().rstrip("/")
            if not url or url in (
                "http://127.0.0.1:54321",
                "http://localhost:54321",
            ):
                raise ValueError(
                    "SUPABASE_URL must point at a real Supabase project "
                    "when STORAGE_BACKEND=supabase."
                )
        return self


settings = Settings()
