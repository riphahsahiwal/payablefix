"""Evaluation (trial) surface (Task 7, completed Task 14).

Invite-gated trial onboarding for controlled, no-cost business
evaluations. Every endpoint is synthetic-data only, mock-ERP only,
and runs through the same tenant isolation (``get_context``), RLS,
and audit chain as the pilot. All writes go through the pooled
``get_conn()`` (commit on success, rollback on error) like every
other endpoint — the redeem path creates the trial tenant, the
membership, and the seeded dataset in ONE transaction.

- ``POST /api/v1/evaluation/invites`` — an admin of a NON-trial
  tenant, or an ``evaluation_operator`` of the dedicated program
  tenant (Phase B, T22-F1), issues a single-use invite code (the
  code is returned once, in the response; only its SHA-256 hash is
  stored). Approver invites need a finite limit at or below the
  issuer's own. Trial tenants may not issue invites (no admin or
  operator exists in a trial). A ``tenant_id`` makes it a
  SECOND-seat invite for that existing trial tenant (the role must
  not already be seated there). The operator is a least-privilege
  role (migration ``20261130120000_evaluation_operator_role.sql``):
  it can run the program-admin surface only — it cannot approve or
  reject invoices, cannot read pilot/trial invoices, cannot set
  approval limits, and cannot touch the pilot tenant. MFA is
  required for the operator in Supabase mode (``_mfa_required_for``).
- ``POST /api/v1/evaluation/redeem`` — public, rate-limited.
  A valid code creates a trial tenant + a restricted membership
  (ap_clerk or approver — NEVER admin) + the deterministic synthetic
  dataset, all in one transaction, and marks the invite used. In
  Supabase mode the user is created first through the GoTrue Auth
  Admin API and the seat is provisioned for that GoTrue user id
  (``provision_trial_membership``); if the DB provision fails, the
  GoTrue user is deleted best-effort so a retry is not blocked.
  Timing-safe 400 for unknown / used / expired codes (the endpoint
  does not tell the caller which). Returns no token: the user signs
  in through the normal login flow.
- ``GET /api/v1/evaluation/trials`` — admin of a non-trial tenant,
  or the evaluation operator, lists trial tenants (their own tenant
  is never listed), with trial expiry, the computed retention date
  (expiry + 30 days), and whether retention is due.
- ``DELETE /api/v1/evaluation/trials/{tenant_id}`` — admin of a
  non-trial tenant, or the evaluation operator, deletes a trial
  tenant (operational rows + its own audit chain + the tenant row;
  the deletion is recorded as a ``trial_deleted`` audit event in the
  CALLER's tenant).
- ``POST /api/v1/evaluation/feedback`` + ``GET`` — trial tenants
  only, optional, never blocks using the evaluation.
- ``GET /api/v1/evaluation/feedback/all`` — program-admin feedback
  dashboard: feedback across all trials, with tenant + expiry +
  retention attached. Admin of a non-trial tenant, or the
  evaluation operator, only.

T22-F1 (Phase B): the hosted pilot has no Admin membership, so no
existing hosted user can issue an invite. The ``evaluation_operator``
role (``PROGRAM_ADMIN_ROLES`` below) closes that gap without adding
an Admin membership to the pilot tenant: the operator is a
founder-controlled user in a dedicated non-trial program tenant,
MFA-enforced in Supabase mode, and can only run the program-admin
surface above. The operator identity + program tenant + membership
are provisioned by the founder at activation time (Phase G) — this
module creates none of them.

Founder approval 2026-11-29 ~19:58 PKT closed Task 7 D-1 (the
evaluation as proposed). The hosted migration (D-2), merge +
publish (D-4), and trial onboarding (D-5) are still separate
founder decisions. The hosted migration is NOT applied.
"""

from __future__ import annotations

import hashlib
import logging
import secrets
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Annotated, Any
from uuid import UUID

import psycopg
from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field

from ap_invoice.api.deps import (
    ApiError,
    RequestContext,
    client_ip,
    get_context,
    rate_limiter,
)
from ap_invoice.auth import hash_password
from ap_invoice.config import settings
from ap_invoice.db import get_conn, set_rls_context
from ap_invoice.services import audit_log
from ap_invoice.services.trial_seed import list_samples, seed_trial_tenant
from ap_invoice.supabase_admin import SupabaseAdminClient, SupabaseAdminError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/evaluation", tags=["evaluation"])

# Roles allowed on the program-admin surface (issue invites, list
# trials, delete a trial, cross-trial feedback dashboard). Phase B
# (T22-F1): `evaluation_operator` is the dedicated, least-privilege
# program operator — a founder-controlled user in a dedicated
# non-trial program tenant. It is NOT an admin: it cannot approve or
# reject invoices, cannot read pilot/trial invoices, cannot set
# approval limits, and cannot touch the pilot tenant (the approval
# and invoice-read gates require approver/admin or clerk roles, and
# the operator holds none of them). The operator's own membership
# approval_limit bounds the approver invites it may issue, exactly
# as an admin's limit does — and confers no approval authority.
PROGRAM_ADMIN_ROLES = ("admin", "evaluation_operator")

# Default trial length and the hard cap (design doc §2.5). Both are
# server-side; the invite payload may request fewer days, never more.
TRIAL_DEFAULT_DAYS = 14
TRIAL_MAX_DAYS = 30

_EVALUATION_NOTICE = (
    "Evaluation only: this workspace contains synthetic invoices and a mock ERP. "
    "Real financial records and live ERP connections are NOT supported in the evaluation."
)


def _hash_code(code: str) -> str:
    return hashlib.sha256(code.encode()).hexdigest()


def _password_is_strong(password: str) -> bool:
    """The register page's client-side bar, enforced server-side
    (design doc §2.2): >= 12 chars with mixed case, a digit, and a
    symbol. A weak password is a 400, not a 422 — the caller gets a
    usable message, and the plaintext never reaches the database."""
    if len(password) < 12:
        return False
    return (
        any(c.isupper() for c in password)
        and any(c.islower() for c in password)
        and any(c.isdigit() for c in password)
        and any(not c.isalnum() for c in password)
    )


class InviteCreateRequest(BaseModel):
    company_name: str = Field(min_length=1, max_length=200)
    role: str = Field(default="ap_clerk")
    approval_limit: Decimal | None = None
    expires_in_days: int = Field(default=TRIAL_DEFAULT_DAYS, ge=1, le=TRIAL_MAX_DAYS)
    note: str | None = Field(default=None, max_length=500)
    # Second seat (Task 14): the id of an EXISTING trial tenant to
    # join. NULL means "create a new trial tenant" (first seat).
    # The target must exist, be a trial, and not already seat the
    # role — validated by the SECURITY DEFINER function (the app
    # role cannot SELECT a trial tenant's row: tenants_read_own).
    tenant_id: UUID | None = None


class RedeemRequest(BaseModel):
    code: str = Field(min_length=8, max_length=128)
    contact_name: str | None = Field(default=None, max_length=200)
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=128)


class FeedbackRequest(BaseModel):
    """All eight feedback fields are optional; at least one must be
    present. Feedback is optional by design and never blocks using
    the evaluation, and it never requires a formal interview."""

    usability_rating: int | None = Field(default=None, ge=1, le=5)
    usability_notes: str | None = Field(default=None, max_length=2000)
    exception_workflow_notes: str | None = Field(default=None, max_length=2000)
    approx_invoice_volume: str | None = Field(default=None, max_length=200)
    current_erp: str | None = Field(default=None, max_length=200)
    decision_role: str | None = Field(default=None, max_length=200)
    procurement_process: str | None = Field(default=None, max_length=2000)
    willingness_to_pay: str | None = Field(default=None, max_length=2000)


@router.post("/invites", status_code=201)
def issue_invite(
    body: InviteCreateRequest, ctx: Annotated[RequestContext, Depends(get_context)]
) -> dict[str, Any]:
    """Issue a single-use evaluation invite. Admin of a non-trial
    tenant, or the evaluation operator of the program tenant, only;
    trial tenants have neither role, so they cannot issue invites
    at all."""
    if ctx.role not in PROGRAM_ADMIN_ROLES:
        raise ApiError("FORBIDDEN", f"Role {ctx.role} cannot perform this action.", 403)
    if ctx.is_trial:
        raise ApiError("FORBIDDEN", "Trial tenants cannot issue invites.", 403)
    if body.role not in ("ap_clerk", "approver", "viewer"):
        raise ApiError(
            "FORBIDDEN",
            "Trial memberships are ap_clerk, approver, or viewer — never admin.",
            403,
        )
    if body.role == "approver":
        if (
            body.approval_limit is None
            or not body.approval_limit.is_finite()
            or body.approval_limit <= 0
        ):
            raise ApiError(
                "VALIDATION_ERROR",
                "An approver invite needs a finite approval limit.",
                400,
            )
        # Same discipline as set_approval_limit (memberships.py): the
        # issuer's own limit bounds what they may grant, and an issuer
        # with no (or non-finite) limit may grant nothing at all. A
        # NULL issuer limit is NOT unbounded — it is no authority.
        if ctx.approval_limit is None or not ctx.approval_limit.is_finite():
            raise ApiError(
                "APPROVAL_LIMIT_NOT_CONFIGURED",
                "You have no approval limit configured, so you cannot grant one.",
                403,
            )
        if body.approval_limit > ctx.approval_limit:
            raise ApiError(
                "FORBIDDEN",
                "An approver invite's limit may not exceed your own approval limit.",
                403,
            )
    rate_limiter.check(f"evaluation_invite:{ctx.user.id}", 10, 60)
    expires_at = datetime.now(UTC) + timedelta(days=body.expires_in_days)
    # The code is `eval-` + 32 hex chars (design doc §2.2); only its
    # SHA-256 hash is stored. The plaintext is returned exactly ONCE,
    # in this response — never in the database, the audit event, or a
    # log line. The issuer delivers it to the prospect out of band.
    code = "eval-" + secrets.token_hex(16)
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT public.issue_evaluation_invite(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                    (
                        ctx.tenant_id,
                        ctx.user.id,
                        _hash_code(code),
                        code[:8],
                        body.company_name,
                        body.role,
                        body.approval_limit,
                        expires_at,
                        ctx.user.email,
                        body.note,
                        body.tenant_id,
                    ),
                )
                row = cur.fetchone()
                if row is None:
                    raise RuntimeError("issue_evaluation_invite returned no row")
                invite_id = row["issue_evaluation_invite"]
        except psycopg.Error as exc:
            # The function re-validates the second-seat target as
            # defense-in-depth (the API cannot SELECT the trial
            # tenant's row — tenants_read_own — so the function is
            # the only check). P0002 unknown tenant, P0003 not a
            # trial, P0004 role already seated.
            if exc.sqlstate == "P0002":
                raise ApiError("NOT_FOUND", "Unknown trial tenant.", 404) from exc
            if exc.sqlstate == "P0003":
                raise ApiError(
                    "VALIDATION_ERROR", "The target tenant is not a trial.", 400
                ) from exc
            if exc.sqlstate == "P0004":
                raise ApiError(
                    "VALIDATION_ERROR",
                    "That role is already seated in this trial.",
                    400,
                ) from exc
            raise
        audit_log.write_audit(
            conn,
            ctx.tenant_id,
            ctx.user.id,
            "evaluation_invite_issued",
            "evaluation_invite",
            invite_id,
            {"role": body.role, "company": body.company_name},
        )
    return {
        "id": str(invite_id),
        "code": code,
        "company_name": body.company_name,
        "role": body.role,
        "expires_at": expires_at.isoformat(),
        "notice": _EVALUATION_NOTICE,
    }


def _redeem_error(exc: psycopg.Error) -> ApiError:
    """Map the redeem/provision functions' P-codes to API errors.
    Unknown, used, and expired codes are one timing-safe 400; a
    taken email is a 409. The transaction rolls back with the error
    (get_conn)."""
    if exc.sqlstate == "P0002":
        return ApiError("EMAIL_TAKEN", "Email already registered.", 409)
    if exc.sqlstate == "P0003":
        # provision_trial_membership only: the GoTrue user the API
        # just created is not visible in auth.users — GoTrue and the
        # DB disagree, a server-side inconsistency, not the caller's
        # fault.
        return ApiError(
            "AUTH_ADMIN_ERROR",
            "Redemption could not be completed; please retry.",
            502,
        )
    if exc.sqlstate == "P0004":
        return ApiError("NOT_FOUND", "Unknown trial tenant.", 404)
    if exc.sqlstate == "P0005":
        return ApiError("VALIDATION_ERROR", "The target tenant is not a trial.", 400)
    if exc.sqlstate == "P0006":
        return ApiError("VALIDATION_ERROR", "The trial has expired.", 400)
    if exc.sqlstate == "P0007":
        return ApiError("VALIDATION_ERROR", "That role is already seated in this trial.", 400)
    return ApiError("VALIDATION_ERROR", "Invalid or expired invite code.", 400)


def _invite_is_valid(code_hash: str) -> bool:
    """Fast pre-check for the Supabase-mode path (read-only, no
    lock): the API checks the code BEFORE creating a GoTrue user, so
    an invalid code never creates an orphan auth user. The provision
    function re-validates under lock, so a race still fails safely.
    (Timing: a valid code is observably slower than an invalid one —
    the code is 128-bit random, so enumeration is infeasible and the
    timing difference leaks nothing usable.)

    F-01: if check_evaluation_invite does not exist yet (42883
    undefined_function — the evaluation migrations are not applied,
    e.g. the pre-D-2 hosted state), the code cannot be validated, so
    it is NOT valid: fail closed with the same timing-safe 400 the
    caller raises for an unknown/used/expired code, never a 500 and
    never a hint about which of those it was. Any other DB error
    re-raises — a genuinely broken database must still surface as a
    5xx, not be masked as an invalid code. This mirrors the stub-mode
    path, where _redeem_error's default branch already maps an
    unmapped sqlstate (including 42883) to the same 400.
    """
    try:
        with get_conn() as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT is_valid FROM public.check_evaluation_invite(%s)",
                (code_hash,),
            )
            row = cur.fetchone()
            return bool(row and row["is_valid"])
    except psycopg.Error as exc:
        if exc.sqlstate != "42883":
            raise
        logger.warning("check_evaluation_invite is missing (42883); treating invite as invalid")
        return False


def _delete_gotrue_user_best_effort(user_id: str) -> None:
    """Delete a GoTrue user created for a redemption whose DB
    provision then failed. Best effort only: the orphan is visible
    in the GoTrue dashboard and the invite itself stays unused, so
    the prospect can retry; log the failure rather than masking the
    original error."""
    try:
        SupabaseAdminClient.from_settings().delete_user(user_id)
    except SupabaseAdminError as exc:
        logger.warning("failed to delete orphan GoTrue user %s: %s", user_id, exc)


@router.post("/redeem", status_code=200)
def redeem_invite(request: Request, body: RedeemRequest) -> dict[str, Any]:
    """Redeem an invite code: creates the trial tenant + restricted
    membership + synthetic dataset in one transaction (or joins the
    existing trial tenant for a second seat — no re-seed, the trial
    period is shared). Public and rate-limited (5/60s per IP and per
    email, same shape as login). Returns no token — the user signs
    in through the normal login flow.

    Supabase mode (Task 14): the user is created first through the
    GoTrue Auth Admin API (email pre-confirmed — the invite code is
    the verification), then the seat is provisioned for that GoTrue
    user id. If the DB provision fails, the GoTrue user is deleted
    best-effort. If the Admin API is unconfigured, redemption fails
    closed with 503 — never silently stubbed."""
    rate_limiter.check(f"evaluation_redeem_ip:{client_ip(request)}", 5, 60)
    rate_limiter.check(f"evaluation_redeem_email:{body.email.strip().lower()}", 5, 60)
    if not _password_is_strong(body.password):
        raise ApiError(
            "VALIDATION_ERROR",
            "Password must be at least 12 characters with mixed case, a digit, and a symbol.",
            400,
        )
    email = body.email.strip().lower()
    code_hash = _hash_code(body.code)
    # The PBKDF2 hash is computed even in Supabase mode (where
    # GoTrue hashes the password itself): it keeps the timing
    # profile uniform across providers.
    password_hash = hash_password(body.password)
    gotrue_user_id: str | None = None
    if settings.auth_provider == "supabase":
        if not _invite_is_valid(code_hash):
            raise ApiError("VALIDATION_ERROR", "Invalid or expired invite code.", 400)
        try:
            admin = SupabaseAdminClient.from_settings()
            created = admin.create_user(email, body.password, contact_name=body.contact_name)
        except SupabaseAdminError as exc:
            raise ApiError(exc.code, str(exc), exc.http_status) from exc
        gotrue_user_id = str(created["id"])
    try:
        with get_conn() as conn:
            try:
                with conn.cursor() as cur:
                    if gotrue_user_id is not None:
                        cur.execute(
                            "SELECT * FROM public.provision_trial_membership(%s, %s, %s, %s)",
                            (code_hash, email, gotrue_user_id, body.contact_name),
                        )
                    else:
                        cur.execute(
                            "SELECT * FROM public.redeem_evaluation_invite(%s, %s, %s, %s)",
                            (code_hash, email, password_hash, body.contact_name),
                        )
                    row = cur.fetchone()
            except psycopg.Error as exc:
                raise _redeem_error(exc) from exc
            if row is None:
                raise RuntimeError("redeem/provision returned no row")
            tenant_id = row["tenant_id"]
            user_id = row["user_id"]
            role = row["role"]
            trial_expires_at = row["trial_expires_at"]
            invite_id = row["invite_id"]
            tenant_created = bool(row["tenant_created"])
            # The redeem/provision function runs as postgres (SECURITY
            # DEFINER), but the seed + audit below run as the app role
            # under RLS: set the context to the new trial user first
            # (they are a member of the tenant from the function's
            # membership insert). The seed runs ONLY on first
            # redemption; a second seat joins the seeded tenant.
            set_rls_context(conn, user_id)
            if tenant_created:
                seed_trial_tenant(conn, tenant_id, user_id)
                event = "trial_created"
            else:
                event = "trial_seat_added"
            audit_log.write_audit(
                conn,
                tenant_id,
                user_id,
                event,
                "tenant",
                tenant_id,
                {
                    "invite_id": str(invite_id),
                    "role": role,
                    "contact_name": body.contact_name,
                },
            )
    except Exception:
        # The DB transaction rolled back; a GoTrue user created for
        # this redemption would now be an orphan — delete it
        # best-effort so a retry with the same email is not blocked.
        if gotrue_user_id is not None:
            _delete_gotrue_user_best_effort(gotrue_user_id)
        raise
    return {
        "tenant_id": str(tenant_id),
        "email": email,
        "role": role,
        "trial_expires_at": (trial_expires_at.isoformat() if trial_expires_at else None),
        "notice": _EVALUATION_NOTICE,
    }


@router.get("/samples")
def samples(ctx: Annotated[RequestContext, Depends(get_context)]) -> dict[str, Any]:
    """Approved examples for this trial only, independent of invoice filters."""
    if not ctx.is_trial:
        raise ApiError("NOT_A_TRIAL_TENANT", "Practice invoices require an active trial.", 403)
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        return {"items": list_samples(conn, ctx.tenant_id)}


@router.get("/trials/{tenant_id}/receipt")
def deletion_receipt(
    tenant_id: UUID, ctx: Annotated[RequestContext, Depends(get_context)]
) -> dict[str, Any]:
    """Reconcile a lost DELETE response from the surviving program audit."""
    if ctx.is_trial or ctx.role not in PROGRAM_ADMIN_ROLES:
        raise ApiError("FORBIDDEN", "Only the program operator can check receipts.", 403)
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        receipt = conn.execute(
            "SELECT payload->'deleted_counts' AS counts, occurred_at FROM public.audit_events "
            "WHERE tenant_id=%s AND entity_type='tenant' AND entity_id=%s "
            "AND event_type='trial_deleted' ORDER BY id DESC LIMIT 1",
            (ctx.tenant_id, tenant_id),
        ).fetchone()
    if receipt is None:
        raise ApiError(
            "NOT_FOUND",
            "No deletion receipt in this workspace. Recheck the due list before retrying.",
            404,
        )
    return {
        "tenant_id": str(tenant_id),
        "deleted_counts": receipt["counts"],
        "deleted_at": receipt["occurred_at"],
    }


@router.get("/trials")
def list_trials(ctx: Annotated[RequestContext, Depends(get_context)]) -> dict[str, Any]:
    """List trial tenants. Admin of a non-trial tenant, or the
    evaluation operator, only — trial tenants see no other trial,
    and never their own operator."""
    if ctx.role not in PROGRAM_ADMIN_ROLES:
        raise ApiError("FORBIDDEN", f"Role {ctx.role} cannot perform this action.", 403)
    if ctx.is_trial:
        raise ApiError("FORBIDDEN", "Trial tenants cannot list other trials.", 403)
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT * FROM public.list_trial_tenants()")
        trials = [dict(r) for r in cur.fetchall()]
    for trial in trials:
        trial["id"] = str(trial["id"])
        trial["trial_expires_at"] = trial["trial_expires_at"].isoformat()
        # Retention (Task 14): expiry + 30 days, computed by the
        # database (tenants.trial_retention_until). retention_due
        # marks trials whose retention window has closed — the
        # founder-triggered deletion list. Compare BEFORE converting
        # to strings: isoformat() first would compare str <= datetime
        # and 500 (found by the Task 14 retention tests, 2026-11-29).
        trial["retention_due"] = bool(
            trial["trial_retention_until"] is not None
            and trial["trial_retention_until"] <= datetime.now(UTC)
        )
        trial["trial_retention_until"] = (
            trial["trial_retention_until"].isoformat()
            if trial["trial_retention_until"] is not None
            else None
        )
        trial["created_at"] = trial["created_at"].isoformat()
    return {"items": trials, "notice": _EVALUATION_NOTICE}


@router.delete("/trials/{tenant_id}")
def delete_trial(
    tenant_id: UUID, ctx: Annotated[RequestContext, Depends(get_context)]
) -> dict[str, Any]:
    """Delete a trial tenant (founder/admin/operator operation). Purges the
    trial's operational rows, its own audit chain, and the tenant row
    itself (design doc §2.6 — hard, irreversible deletion). The
    ``trial_deleted`` audit event is written in the CALLER's tenant
    in the same transaction, so the deletion record survives the
    trial it describes."""
    if ctx.role not in PROGRAM_ADMIN_ROLES:
        raise ApiError("FORBIDDEN", f"Role {ctx.role} cannot perform this action.", 403)
    if ctx.is_trial:
        raise ApiError("FORBIDDEN", "Trial tenants cannot delete other trials.", 403)
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        try:
            with conn.cursor() as cur:
                # Recheck the authoritative retention date on every request.
                # An old browser tab cannot authorize deletion of an active trial.
                cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (str(tenant_id),))
                cur.execute(
                    "SELECT trial_retention_until <= now() AS due"
                    " FROM public.list_trial_tenants() WHERE id = %s",
                    (tenant_id,),
                )
                target = cur.fetchone()
                if target is not None and target["due"] is not True:
                    raise ApiError(
                        "RETENTION_PENDING", "The trial retention period has not ended.", 409
                    )
                cur.execute("SELECT public.delete_trial_tenant(%s)", (tenant_id,))
                row = cur.fetchone()
                if row is None:
                    raise RuntimeError("delete_trial_tenant returned no row")
                counts = row["delete_trial_tenant"]
        except psycopg.Error as exc:
            if exc.sqlstate == "P0003":
                raise ApiError("NOT_FOUND", "Unknown trial tenant.", 404) from exc
            # P0004: the target is not a trial tenant — it can never
            # be deleted through this path.
            raise ApiError(
                "VALIDATION_ERROR",
                "Only trial tenants can be deleted through this path.",
                400,
            ) from exc
        audit_log.write_audit(
            conn,
            ctx.tenant_id,
            ctx.user.id,
            "trial_deleted",
            "tenant",
            tenant_id,
            {"deleted_counts": counts},
        )
    return {"tenant_id": str(tenant_id), "deleted_counts": counts}


@router.post("/feedback", status_code=201)
def submit_feedback(
    body: FeedbackRequest, ctx: Annotated[RequestContext, Depends(get_context)]
) -> dict[str, Any]:
    """Submit evaluation feedback. Trial tenants only; all fields
    optional, at least one required. Optional by design — it never
    blocks using the evaluation."""
    if not ctx.is_trial:
        raise ApiError(
            "NOT_A_TRIAL_TENANT",
            "Feedback is collected only from evaluation trials.",
            403,
        )
    if not any(
        v is not None
        for v in (
            body.usability_rating,
            body.usability_notes,
            body.exception_workflow_notes,
            body.approx_invoice_volume,
            body.current_erp,
            body.decision_role,
            body.procurement_process,
            body.willingness_to_pay,
        )
    ):
        raise ApiError("VALIDATION_ERROR", "Feedback needs at least one field.", 400)
    answered = sum(
        1
        for v in (
            body.usability_rating,
            body.usability_notes,
            body.exception_workflow_notes,
            body.approx_invoice_volume,
            body.current_erp,
            body.decision_role,
            body.procurement_process,
            body.willingness_to_pay,
        )
        if v is not None
    )
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO public.evaluation_feedback"
                " (tenant_id, user_id, usability_rating, usability_notes,"
                "  exception_workflow_notes, approx_invoice_volume, current_erp,"
                "  decision_role, procurement_process, willingness_to_pay)"
                " VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id",
                (
                    ctx.tenant_id,
                    ctx.user.id,
                    body.usability_rating,
                    body.usability_notes,
                    body.exception_workflow_notes,
                    body.approx_invoice_volume,
                    body.current_erp,
                    body.decision_role,
                    body.procurement_process,
                    body.willingness_to_pay,
                ),
            )
            row = cur.fetchone()
            if row is None:
                raise RuntimeError("feedback insert returned no row")
            feedback_id = row["id"]
        audit_log.write_audit(
            conn,
            ctx.tenant_id,
            ctx.user.id,
            "evaluation_feedback_submitted",
            "evaluation_feedback",
            feedback_id,
            {"answered_fields": answered},
        )
    return {"id": str(feedback_id)}


@router.get("/feedback")
def list_feedback(ctx: Annotated[RequestContext, Depends(get_context)]) -> dict[str, Any]:
    """List the calling trial tenant's own feedback (tenant-scoped
    by get_context; RLS is the second control)."""
    if not ctx.is_trial:
        raise ApiError(
            "NOT_A_TRIAL_TENANT",
            "Feedback is collected only from evaluation trials.",
            403,
        )
    with get_conn() as conn:
        set_rls_context(conn, ctx.user.id)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, usability_rating, usability_notes,"
                " exception_workflow_notes, approx_invoice_volume, current_erp,"
                " decision_role, procurement_process, willingness_to_pay, created_at"
                " FROM public.evaluation_feedback WHERE tenant_id = %s"
                " ORDER BY created_at",
                (ctx.tenant_id,),
            )
            rows = [dict(r) for r in cur.fetchall()]
    for row in rows:
        row["id"] = str(row["id"])
        row["created_at"] = row["created_at"].isoformat()
    return {"items": rows}


@router.get("/feedback/all")
def list_all_feedback(ctx: Annotated[RequestContext, Depends(get_context)]) -> dict[str, Any]:
    """Feedback dashboard (Task 14): the program admin reads
    feedback across ALL trials, with the tenant name + trial expiry
    + retention date attached so the retention-driven deletion
    workflow can find it. Admin of a non-trial tenant, or the
    evaluation operator, only; trial users keep GET
    /evaluation/feedback (own tenant, RLS-enforced). The SECURITY
    DEFINER function is the data source; this gate is the
    authorization."""
    if ctx.role not in PROGRAM_ADMIN_ROLES:
        raise ApiError("FORBIDDEN", f"Role {ctx.role} cannot perform this action.", 403)
    if ctx.is_trial:
        raise ApiError("FORBIDDEN", "Trial tenants cannot list other trials' feedback.", 403)
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT * FROM public.list_all_evaluation_feedback()")
        rows = [dict(r) for r in cur.fetchall()]
    for row in rows:
        row["id"] = str(row["id"])
        row["tenant_id"] = str(row["tenant_id"])
        row["trial_expires_at"] = (
            row["trial_expires_at"].isoformat() if row["trial_expires_at"] else None
        )
        row["trial_retention_until"] = (
            row["trial_retention_until"].isoformat() if row["trial_retention_until"] else None
        )
        row["created_at"] = row["created_at"].isoformat()
    return {"items": rows, "notice": _EVALUATION_NOTICE}
