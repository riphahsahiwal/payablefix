"""Containment-only ASGI entry point. Never mount the business routers here."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import RequestResponseEndpoint
from starlette.responses import Response

from ap_invoice.api import auth
from ap_invoice.config import settings
from ap_invoice.db import get_conn
from ap_invoice.main import RequestIdMiddleware, _envelope, health
from ap_invoice.main import app as regular_api

_ALLOWED = {
    ("GET", "/health"),
    ("GET", "/api/v1/auth/me"),
    ("POST", "/api/v1/auth/logout"),
}


@asynccontextmanager
async def _lifespan(_: FastAPI) -> AsyncIterator[None]:
    if (
        not settings.financial_actions_held
        or settings.auth_provider != "supabase"
        or settings.llm_provider != "none"
        or settings.erp_adapter != "mock"
        or settings.app_env not in {"pilot", "staging", "production", "prod"}
    ):
        raise RuntimeError("Unsafe recovery configuration")
    with get_conn() as conn:
        status = conn.execute(
            """
            SELECT current_user = 'ap_invoice_app' AND session_user = current_user
              AND NOT (rolsuper OR rolbypassrls OR rolcreaterole OR rolcreatedb OR rolreplication)
              AND NOT has_any_column_privilege(current_user, 'public.schema_migrations',
                                                'INSERT,UPDATE,REFERENCES')
              AND NOT has_table_privilege(current_user, 'public.schema_migrations',
                                           'DELETE,TRUNCATE,TRIGGER,MAINTAIN')
              AND NOT EXISTS (
                SELECT FROM pg_roles r
                WHERE r.rolname IN ('anon','authenticated','service_role')
                AND has_table_privilege(r.oid, 'public.schema_migrations',
                                        'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,TRIGGER,REFERENCES,MAINTAIN')
              ) AS safe
            FROM pg_roles WHERE rolname=current_user
            """
        ).fetchone()
        if status is None or status["safe"] is not True:
            raise RuntimeError("Recovery requires restricted access to the migration ledger")
    yield


app = FastAPI(
    title="PayableFix recovery",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
    redirect_slashes=False,
    lifespan=_lifespan,
    exception_handlers=regular_api.exception_handlers.copy(),
)


@app.middleware("http")
async def contain(request: Request, call_next: RequestResponseEndpoint) -> Response:
    if (request.method, request.scope["path"]) not in _ALLOWED:
        return _envelope(
            request,
            "FINANCIAL_ACTION_HOLD",
            "Business operations are paused for recovery.",
            403,
            {},
        )
    return await call_next(request)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
)
app.add_middleware(RequestIdMiddleware)
app.add_api_route("/api/v1/auth/me", auth.me, methods=["GET"])
app.add_api_route("/api/v1/auth/logout", auth.logout, methods=["POST"])


@app.get("/health")
def recovery_health() -> JSONResponse:
    result = health()
    return JSONResponse(
        {**result, "mode": "recovery", "financial_action_hold": True},
        status_code=200 if result["db"] == "up" else 503,
    )
