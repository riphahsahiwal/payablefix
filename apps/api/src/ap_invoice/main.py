"""FastAPI entry point.

Mounts the ``/api/v1`` routers, the standard error envelope
(API.md §6) and a request-ID middleware. No business logic lives here.
"""

import time
import uuid
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException
from starlette.middleware.base import BaseHTTPMiddleware

from ap_invoice.api import auth as auth_router
from ap_invoice.api import evaluation as evaluation_router
from ap_invoice.api import exceptions as exceptions_router
from ap_invoice.api import invoices as invoices_router
from ap_invoice.api import memberships as memberships_router
from ap_invoice.api import readonly as readonly_router
from ap_invoice.api import research as research_router
from ap_invoice.api.deps import ApiError
from ap_invoice.config import settings
from ap_invoice.db import get_conn
from ap_invoice.logging import (
    configure_logging,
    get_logger,
    reset_request_id,
    set_request_id,
)

configure_logging(settings.log_level)
logger = get_logger(__name__)

app = FastAPI(title="AP Invoice Exception Agent API", version="0.2.0")


class RequestIdMiddleware(BaseHTTPMiddleware):
    """Assign ``X-Request-ID`` to every request/response and log it.

    The request ID lives in a contextvar for the request's lifetime,
    so every log line the request produces carries it. One INFO line
    per request (method, path, status, duration) — path only, never
    the query string, headers or body. ``/health`` is skipped: the
    Docker HEALTHCHECK hits it every 30 s and would spam the log.
    """

    async def dispatch(self, request: Request, call_next):  # type: ignore[no-untyped-def]
        request_id = request.headers.get("X-Request-ID") or f"req_{uuid.uuid4().hex[:12]}"
        request.state.request_id = request_id
        token = set_request_id(request_id)
        started = time.monotonic()
        status = 500
        try:
            response = await call_next(request)
            status = response.status_code
            response.headers["X-Request-ID"] = request_id
            return response
        finally:
            duration_ms = round((time.monotonic() - started) * 1000, 1)
            if request.url.path != "/health":
                logger.info(
                    "request",
                    extra={
                        "event": "http_request",
                        "method": request.method,
                        "path": request.url.path,
                        "status": status,
                        "duration_ms": duration_ms,
                    },
                )
            reset_request_id(token)


app.add_middleware(RequestIdMiddleware)
# Browsers enforce CORS: without this, the web app on :3000 cannot call
# the API at all (every login failed in the browser while curl worked).
# Origins come from CORS_ORIGINS; auth uses a Bearer header, so no
# credentials mode is needed.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Idempotency-Key", "X-Request-ID"],
)


def _envelope(
    request: Request, code: str, message: str, status: int, details: dict[str, Any]
) -> JSONResponse:
    request_id = getattr(request.state, "request_id", "req_unknown")
    return JSONResponse(
        status_code=status,
        content={
            "error": {
                "code": code,
                "message": message,
                "details": details,
                "request_id": request_id,
            }
        },
    )


@app.exception_handler(ApiError)
async def api_error_handler(request: Request, exc: ApiError) -> JSONResponse:
    """Standard envelope for expected errors."""
    # Log code + status only: the details dict can carry identifiers
    # (e.g. duplicate_of) and the message is recoverable from the code.
    logger.warning(
        "api error",
        extra={"event": "api_error", "code": exc.code, "status": exc.http_status},
    )
    return _envelope(request, exc.code, exc.message, exc.http_status, exc.details)


@app.exception_handler(HTTPException)
async def http_error_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Auth errors (raised as HTTPException by the auth dependencies)
    use the standard envelope too (API.md §6): the deps carry
    ``detail={"code", "message"}``. Any other HTTPException keeps
    FastAPI's default ``{"detail": ...}`` shape untouched.
    (Pydantic request-validation 422s are handled separately by
    ``validation_error_handler`` (C-08), which strips echoed values.)
    """
    detail = exc.detail
    if isinstance(detail, dict) and "code" in detail and "message" in detail:
        logger.warning(
            "api error",
            extra={
                "event": "api_error",
                "code": str(detail["code"]),
                "status": exc.status_code,
            },
        )
        return _envelope(request, str(detail["code"]), str(detail["message"]), exc.status_code, {})
    logger.warning(
        "http error",
        extra={"event": "http_error", "status": exc.status_code},
    )
    return JSONResponse(status_code=exc.status_code, content={"detail": detail})


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """422s that name the field but never echo the value (C-08).

    FastAPI's default 422 body carries each error's ``input`` — the
    submitted value verbatim — which can leak data across
    tenant/context boundaries in edge cases. This handler keeps the
    same top-level ``{"detail": [...]}`` shape but strips every
    value-carrying key: only ``loc`` (field path), ``msg`` (generic
    message) and ``type`` survive. The log carries field paths
    only, never values.
    """
    errors = [
        {
            "loc": list(err.get("loc", [])),
            "msg": err.get("msg", "Invalid value."),
            "type": err.get("type", ""),
        }
        for err in exc.errors()
    ]
    logger.warning(
        "validation error",
        extra={
            "event": "validation_error",
            "status": 422,
            "fields": [".".join(str(p) for p in e["loc"]) for e in errors],
        },
    )
    return JSONResponse(status_code=422, content={"detail": errors})


@app.exception_handler(Exception)
async def unhandled_handler(request: Request, exc: Exception) -> JSONResponse:
    """Never leak a stack trace; the envelope carries a correlation ID."""
    # The traceback goes to the log (redacted by the formatter); the
    # client only ever sees the envelope + request_id.
    logger.exception("unhandled error", extra={"event": "unhandled_error"})
    return _envelope(request, "INTERNAL_ERROR", "An unexpected error occurred.", 500, {})


app.include_router(auth_router.router, prefix="/api/v1")
app.include_router(evaluation_router.router, prefix="/api/v1")
app.include_router(memberships_router.router, prefix="/api/v1")
app.include_router(invoices_router.router, prefix="/api/v1")
app.include_router(exceptions_router.router, prefix="/api/v1")
app.include_router(readonly_router.master_router, prefix="/api/v1")
app.include_router(readonly_router.audit_router, prefix="/api/v1")
app.include_router(readonly_router.metrics_router, prefix="/api/v1")
app.include_router(readonly_router.settings_router, prefix="/api/v1")
app.include_router(research_router.router, prefix="/api/v1")


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness probe: service up, DB reachable, schema state, safe mode.

    B-04: ``schema_version`` is the latest filename recorded in
    ``public.schema_migrations`` — the exact applied schema — not the
    old table-existence heuristic. When the tracker table is absent
    (pre-migration DB) the heuristic is the fallback; a failed probe
    query never fails the endpoint itself.
    """
    db_status = "down"
    schema_version = "v1-not-applied"
    try:
        with get_conn() as conn, conn.cursor() as cur:
            cur.execute("SELECT 1")
            db_status = "up"
            try:
                cur.execute("SELECT max(filename) AS latest FROM public.schema_migrations")
                row = cur.fetchone()
                if row and row["latest"]:
                    schema_version = row["latest"]
                else:
                    schema_version = _schema_heuristic(cur)
            except Exception:  # noqa: BLE001 -- tracker missing; fall back, never fail the probe
                # The failed query aborted the transaction; roll back
                # before running the fallback query.
                conn.rollback()
                schema_version = _schema_heuristic(cur)
    except Exception:  # noqa: BLE001 -- health probe must never raise
        db_status = "down"
    return {
        "status": "ok" if db_status == "up" else "degraded",
        "service": "ap-invoice-api",
        "llm_provider": settings.llm_provider,
        "erp_adapter": settings.erp_adapter,
        "db": db_status,
        "schema_version": schema_version,
    }


def _schema_heuristic(cur: Any) -> str:
    """Best-effort schema state when the migration tracker is absent."""
    try:
        cur.execute(
            "SELECT to_regclass('public.invoices') AS t, to_regclass('public.tenant_settings') AS s"
        )
        row = cur.fetchone()
        if row and row["t"] is not None:
            if row["s"] is not None:
                return "v1+v2-applied"
            return "v1-applied"
    except Exception:  # noqa: BLE001, S110 -- health probe must never raise
        pass
    return "v1-not-applied"
