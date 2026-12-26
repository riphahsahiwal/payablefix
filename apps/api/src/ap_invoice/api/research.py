"""Synthetic review behind a server switch. No posting or approval endpoints."""

import re
from base64 import b64encode
from collections.abc import Iterator
from datetime import UTC, datetime
from typing import Annotated, Literal
from urllib.parse import urlsplit
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query, Response
from pydantic import BaseModel, ConfigDict, Field, StrictBool, field_validator

from ap_invoice.api.deps import ApiError, RequestContext, get_context
from ap_invoice.config import settings
from ap_invoice.db import get_conn
from ap_invoice.domain import accounting
from ap_invoice.domain.research import Invalid, digest, hypothetical, parse_export
from ap_invoice.services.report_files import export
from ap_invoice.services.research import Data, Problem, Review


def enabled() -> None:
    db = urlsplit(settings.database_url)
    if not (
        settings.research_enabled
        and settings.app_env in ("dev", "test")
        and settings.auth_provider == "stub"
        and settings.erp_adapter == "mock"
        and db.hostname in ("127.0.0.1", "localhost", "::1")
        and db.scheme in ("postgres", "postgresql")
        and db.path == "/ap_invoice_test"
        and not db.query
        and not db.fragment
    ):
        raise ApiError("NOT_FOUND", "Research workspace disabled.", 404)


router = APIRouter(prefix="/research", tags=["synthetic research"], dependencies=[Depends(enabled)])


def reviewer(
    ctx: Annotated[RequestContext, Depends(get_context)],
    company: Annotated[UUID, Header(alias="X-Company-ID")],
) -> Iterator[Review]:
    if ctx.is_trial or company != ctx.tenant_id:
        raise ApiError("FORBIDDEN", "This company is unavailable.", 403)
    try:
        with get_conn() as conn:
            yield Review(conn, ctx.tenant_id, ctx.user.id, ctx.role)
    except Invalid as e:
        raise ApiError("INVALID_EXPORT", str(e), 422) from e
    except Problem as e:
        raise ApiError(
            {403: "FORBIDDEN", 404: "NOT_FOUND", 409: "CONFLICT"}[e.status], e.message, e.status
        ) from e


def key(value: Annotated[str | None, Header(alias="Idempotency-Key")] = None) -> str:
    if not value or not value.strip() or len(value) > 128:
        raise ApiError("VALIDATION_ERROR", "A request key is required.", 400)
    return value


Session = Annotated[Review, Depends(reviewer)]
Key = Annotated[str, Depends(key)]
Fingerprint = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


class Payload(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Cutoff(Payload):
    as_of: str

    @field_validator("as_of")
    @classmethod
    def normalize_cutoff(cls, value: str) -> str:
        if not re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])",
            value,
        ):
            raise ValueError("Supply a timestamp with an explicit offset.")
        try:
            return datetime.fromisoformat(value).astimezone(UTC).isoformat()
        except (OverflowError, ValueError) as err:
            raise ValueError("Invalid cutoff.") from err


class Export(Cutoff):
    files: dict[str, str] = Field(min_length=4, max_length=5)
    complete: StrictBool

    def sources(self) -> dict[str, Data]:
        cases = parse_export(self.files, self.complete)
        return {ref: {**src, "as_of": self.as_of} for ref, src in cases.items()}


class Publish(Export):
    digest: Fingerprint


class Revision(Payload):
    version: int = Field(gt=0, strict=True)


class Note(Revision):
    kind: Literal["evidence_requested", "disputed", "reviewed"]
    message: str = Field(min_length=1, max_length=500)


class Receipts(Revision, Cutoff):
    receipts: str = Field(min_length=1, max_length=200000)


class Refresh(Receipts):
    digest: Fingerprint


@router.post("/batches/check")
def check(body: Export, session: Session) -> Data:
    cases = body.sources()
    return {
        "company": str(session.tenant),
        "currency": "PKR",
        "complete": body.complete,
        "as_of": body.as_of,
        "digest": digest(cases),
        "cases": len(cases),
        "mapping": {k: csv.splitlines()[0].removeprefix("\ufeff") for k, csv in body.files.items()},
        "rows": {k: sum(len(v[k]) for v in cases.values()) for k in body.files if k != "history"},
        "history_rows": len(body.files["history"].splitlines()) - 1,
    }


@router.post("/batches", status_code=201)
def publish(body: Publish, session: Session, request_key: Key) -> Data:
    session.admin()
    return session.command(
        request_key,
        {"action": "publish", **body.model_dump()},
        lambda: session.publish(body.sources(), body.digest),
    )


@router.get("/batches/{batch_id}")
def batch(batch_id: UUID, session: Session) -> Data:
    return session.batch(batch_id)


@router.get("/cases")
def cases(
    session: Session,
    cursor: UUID | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    state: Literal["hold", "no_line_flag"] | None = None,
    currency: Literal["PKR"] = "PKR",
) -> Data:
    return session.queue(cursor, limit, state)


@router.get("/cases/{case_id}")
def case(case_id: UUID, session: Session) -> Data:
    return session.case(case_id)


@router.get("/cases/{case_id}/history")
def history(case_id: UUID, session: Session) -> Data:
    items = session.history(case_id)
    latest = items[-1]
    latest["hypothetical"] = hypothetical(latest["source"])
    return {"items": items}


@router.post("/cases/{case_id}/receipts/check")
def compare(case_id: UUID, body: Receipts, session: Session) -> Data:
    return session.receipts(case_id, body.version, body.receipts, body.as_of)


@router.post("/cases/{case_id}/refresh")
def refresh(case_id: UUID, body: Refresh, session: Session, request_key: Key) -> Data:
    session.admin()
    return session.command(
        request_key,
        {"action": "refresh", "case": str(case_id), **body.model_dump()},
        lambda: session.receipts(case_id, body.version, body.receipts, body.as_of, body.digest),
    )


@router.post("/cases/{case_id}/notes", status_code=201)
def note(case_id: UUID, body: Note, session: Session, request_key: Key) -> Data:
    message = body.message.strip()
    if not message or any(ord(c) < 32 and c not in "\n\r\t" for c in message):
        raise ApiError("VALIDATION_ERROR", "Enter a review note.", 422)
    payload = {"kind": body.kind, "message": message}
    return session.command(
        request_key,
        {"action": "note", "case": str(case_id), **body.model_dump()},
        lambda: session.note(case_id, body.version, payload),
    )


class AccountingInput(Payload):
    as_of: str = Field(min_length=10, max_length=10)
    files: dict[str, str] = Field(min_length=11, max_length=11)


class AccountingPreview(AccountingInput):
    reports: dict[str, list[dict[str, str]]]


@router.get("/accounting")
def accounting_sample(session: Session, response: Response) -> AccountingPreview:
    """Return the synthetic example only after the usual live membership checks."""
    return accounting_preview(
        AccountingInput(as_of="2026-12-21", files=accounting.sample()), session, response
    )


@router.post("/accounting")
def accounting_preview(
    body: AccountingInput, session: Session, response: Response
) -> AccountingPreview:
    """Calculate a single synthetic snapshot without storing or issuing anything."""
    response.headers["Cache-Control"] = "private, no-store"
    return AccountingPreview(
        as_of=body.as_of, files=body.files, reports=accounting.review(body.as_of, body.files)
    )


class DownloadRequest(AccountingInput):
    kind: Literal["pdf", "xlsx"]
    report: str = Field(pattern=r"^[a-z]{1,16}$")


class Download(BaseModel):
    content: str


@router.post("/accounting/export")
def download_report(body: DownloadRequest, session: Session, response: Response) -> Download:
    """Recompute one full report under the same research-only access checks."""
    response.headers["Cache-Control"] = "private, no-store"
    payload = export(body.kind, body.report, body.as_of, accounting.review(body.as_of, body.files))
    return Download(content=b64encode(payload).decode("ascii"))
