#!/usr/bin/env python3
"""Verify the hosted audit hash chain for a tenant (read-only).

Fetches the tenant's audit events through the Supabase Management API
SQL endpoint (direct psql is blocked by this VM's egress proxy) and
recomputes the chain with the application's own domain functions
(``ap_invoice.domain.audit``), exactly as ``verify_chain`` does:
``hash = SHA256((prev_hash or "") + canonical_json(envelope))``.

Also checks event coverage for the seeded pilot data and that the
append-only trigger blocks UPDATE/DELETE on audit rows.

Usage:
  python3 scripts/verify-audit-chain.py [--project-ref REF]
      [--tenant UUID] [--no-trigger-check]
Default tenant is the PayableFix Pilot tenant.
Exit 0 only when the chain is intact, coverage holds, and the trigger
blocks the write attempt. Read-only: the trigger check runs inside a
transaction that is rolled back (and the trigger raises before any
write lands anyway).
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "apps" / "api" / "src"))
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from ap_invoice.domain.audit import canonical_json, chain_hash  # noqa: E402
from dynamic_credentials import add_surrogate_to_request, read_response_body  # noqa: E402

API = "https://api.supabase.com"
DEFAULT_REF = "aizmwpvdherbyuznpzur"
PILOT_TENANT = "11111111-1111-4111-8111-111111111111"


def _mgmt(ref: str, sql: str) -> list:
    data = json.dumps({"query": sql}).encode()
    req = urllib.request.Request(
        f"{API}/v1/projects/{ref}/database/query", data=data, method="POST",
        headers={"Content-Type": "application/json"},
    )
    add_surrogate_to_request(
        req, "custom.supabase", entry_name="access_token",
        allowed_hosts=["api.supabase.com"],
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(read_response_body(resp))
    except urllib.error.HTTPError as e:
        raise SystemExit(f"hosted SQL HTTP {e.code}: {e.read().decode()[:400]}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project-ref", default=DEFAULT_REF)
    ap.add_argument("--tenant", default=PILOT_TENANT)
    ap.add_argument("--no-trigger-check", action="store_true")
    args = ap.parse_args()

    rows = _mgmt(
        args.project_ref,
        "SELECT id, tenant_id, actor_id, event_type, entity_type,"
        " entity_id, payload, prev_hash, hash"
        " FROM public.audit_events WHERE tenant_id ="
        f" '{args.tenant}' ORDER BY id",
    )
    prev: str | None = None
    broken = None
    for row in rows:
        canonical = canonical_json(
            {
                "tenant_id": str(row["tenant_id"]),
                "actor_id": str(row["actor_id"]) if row["actor_id"] else None,
                "event_type": row["event_type"],
                "entity_type": row["entity_type"],
                "entity_id": str(row["entity_id"]) if row["entity_id"] else None,
                "payload": row["payload"],
            }
        )
        if row["prev_hash"] != prev or row["hash"] != chain_hash(prev, canonical):
            broken = row["id"]
            break
        prev = row["hash"]
    print(f"events checked: {len(rows)}")
    print(f"chain intact: {broken is None}"
          + ("" if broken is None else f" (first broken id {broken})"))
    print("by event_type:", dict(Counter(r["event_type"] for r in rows)))

    # Coverage: every invoice has an invoice_uploaded event; every
    # exception has exception_created; decided/posted counts match.
    uploaded = {
        r["entity_id"] for r in rows if r["event_type"] == "invoice_uploaded"
    }
    invoices = _mgmt(
        args.project_ref,
        "SELECT id FROM public.invoices WHERE tenant_id ="
        f" '{args.tenant}'",
    )
    missing_upload = [i["id"] for i in invoices if i["id"] not in uploaded]
    print(f"invoices: {len(invoices)}, missing invoice_uploaded: {missing_upload}")
    exceptions = _mgmt(
        args.project_ref,
        "SELECT id FROM public.exceptions WHERE tenant_id ="
        f" '{args.tenant}'",
    )
    created = {
        r["entity_id"] for r in rows if r["event_type"] == "exception_created"
    }
    missing_created = [e["id"] for e in exceptions if e["id"] not in created]
    print(f"exceptions: {len(exceptions)}, missing exception_created: {missing_created}")
    decided = sum(1 for r in rows if r["event_type"] == "exception_decided")
    posted = sum(1 for r in rows if r["event_type"] == "invoice_posted")
    decided_rows = _mgmt(
        args.project_ref,
        "SELECT count(*) AS n FROM public.exceptions WHERE tenant_id ="
        f" '{args.tenant}' AND status IN ('approved', 'rejected')",
    )
    decided_expected = decided_rows[0]["n"]
    # Posted-invoice count is read from the DB, like the decided check:
    # the seeded pilot has 1, but any invoice posted through the API
    # (e.g. a hosted smoke test) legitimately raises it. Comparing
    # against a hardcoded 1 made the script FAIL after a valid post.
    posted_rows = _mgmt(
        args.project_ref,
        "SELECT count(*) AS n FROM public.invoices WHERE tenant_id ="
        f" '{args.tenant}' AND status = 'posted'",
    )
    posted_expected = posted_rows[0]["n"]
    print(
        f"exception_decided: {decided} (decided exceptions in DB:"
        f" {decided_expected}), invoice_posted: {posted} (posted invoices"
        f" in DB: {posted_expected})"
    )

    trigger_ok = None
    if not args.no_trigger_check and rows:
        first = rows[0]["id"]
        try:
            _mgmt(
                args.project_ref,
                f"BEGIN; UPDATE public.audit_events SET hash = 'x' WHERE id = {first};"
                " ROLLBACK;",
            )
            trigger_ok = False  # update went through — trigger failed
        except SystemExit as exc:
            trigger_ok = "trigger" in str(exc).lower() or "audit" in str(exc).lower()
            print(f"trigger check: UPDATE blocked ({str(exc)[:200]})")
    print(f"append-only trigger blocks UPDATE: {trigger_ok}")

    ok = (
        broken is None
        and not missing_upload
        and not missing_created
        and decided == decided_expected
        and posted == posted_expected
        and (args.no_trigger_check or trigger_ok is True)
    )
    print("AUDIT VERIFICATION:", "PASS" if ok else "FAIL")
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
