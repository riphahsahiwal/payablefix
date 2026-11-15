#!/usr/bin/env python3
"""Seed the HOSTED pilot database with synthetic data from the local dev DB.

Copies the reference data (tenants, vendors, contracts, POs, GRNs,
invoices, match results, exceptions, approvals, ERP postings, audit
events) from a fresh local ``make seed`` into the hosted Supabase
project via the Management API SQL endpoint (direct psql is blocked by
this VM's egress proxy).

Hosted-safe by design — this script NEVER touches identity:
  * ``auth.users`` and ``memberships`` are NOT in the table list and
    the transformed SQL is asserted to contain neither.
  * No demo accounts are created. No default passwords exist anywhere.
  * ``invoices.uploaded_by`` and ``approvals.decided_by`` reference
    local stub users that do not exist in hosted ``auth.users``; both
    columns are nullable, so those values are remapped to NULL.
    ``audit_events.actor_id`` has no FK, so the audit hash chain is
    copied untouched and stays verifiable.
  * The demo tenant is renamed "PayableFix Pilot" in the hosted copy
    (same UUID, so seeded rows keep their references).

Usage:
  python3 scripts/seed-hosted.py [--dry-run] [--project-ref REF]
  --dry-run prints the per-table row counts and the transformed SQL
  for the first table without applying anything.

Refuses to run if the hosted DB already holds invoices (re-seed needs
an explicit manual truncate of the seeded tables first — never
automatic, never touching auth.users).

Secrets: the Supabase PAT reaches the Management API through the
connected vault credential (surrogate); nothing is printed or stored.
The local dev DSN is read from the repo .env (ADMIN_DATABASE_URL).
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_response_body

REPO = Path(__file__).resolve().parent.parent
API = "https://api.supabase.com"
DEFAULT_REF = "aizmwpvdherbyuznpzur"

# FK order for apply: parents first.
TABLES = [
    "tenants",
    "tenant_settings",
    "vendors",
    "contracts",
    "contract_prices",
    "purchase_orders",
    "po_lines",
    "goods_receipts",
    "grn_lines",
    "invoices",
    "invoice_lines",
    "match_results",
    "exceptions",
    "approvals",
    "erp_postings",
    "audit_events",
]

CLERK_UUID = "33333333-3333-4333-8333-333333333331"
ADMIN_UUID = "33333333-3333-4333-8333-333333333333"
FORBIDDEN = ("auth.users", "memberships", "demo1234", "password_hash", "TRUNCATE")


def _load_local_dsn() -> str:
    env = REPO / ".env"
    for line in env.read_text().splitlines():
        if line.startswith("ADMIN_DATABASE_URL="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("ADMIN_DATABASE_URL not found in repo .env")


def _pg_env(dsn: str) -> dict[str, str]:
    u = urllib.parse.urlparse(dsn)
    env = dict(os.environ)
    env["PGPASSWORD"] = urllib.parse.unquote(u.password or "")
    return env


def _local_counts(dsn: str) -> dict[str, int]:
    u = urllib.parse.urlparse(dsn)
    out: dict[str, int] = {}
    for table in TABLES:
        r = subprocess.run(
            [
                "psql", "-h", u.hostname or "127.0.0.1", "-p", str(u.port or 5432),
                "-U", u.username or "postgres", "-d", u.path.lstrip("/"),
                "-t", "-A", "-c", f"SELECT count(*) FROM public.{table}",
            ],
            capture_output=True, text=True, env=_pg_env(dsn), check=True,
        )
        out[table] = int(r.stdout.strip())
    return out


def _dump_table(dsn: str, table: str) -> str:
    u = urllib.parse.urlparse(dsn)
    r = subprocess.run(
        [
            "pg_dump", "-h", u.hostname or "127.0.0.1", "-p", str(u.port or 5432),
            "-U", u.username or "postgres", "-d", u.path.lstrip("/"),
            "--data-only", "--column-inserts", f"--table=public.{table}",
        ],
        capture_output=True, text=True, env=_pg_env(dsn), check=True,
    )
    return r.stdout


def _transform(table: str, sql: str) -> str:
    lines = []
    for line in sql.splitlines():
        # pg_dump 16 emits psql meta-commands (\restrict / \unrestrict)
        # and a search_path reset; the Management API SQL endpoint takes
        # plain SQL only, so drop them. All INSERTs are schema-qualified.
        if line.startswith("\\"):
            continue
        if "set_config('search_path'" in line:
            continue
        if line.startswith(f"INSERT INTO public.invoices "):
            line = line.replace(f"'{CLERK_UUID}'", "NULL").replace(
                f"'{ADMIN_UUID}'", "NULL"
            )
        elif line.startswith("INSERT INTO public.approvals "):
            line = line.replace(f"'{CLERK_UUID}'", "NULL").replace(
                f"'{ADMIN_UUID}'", "NULL"
            )
        elif line.startswith("INSERT INTO public.tenants "):
            line = line.replace("'Demo Traders'", "'PayableFix Pilot'")
        lines.append(line)
    out = "\n".join(lines)
    for bad in FORBIDDEN:
        if bad in out:
            raise SystemExit(f"refusing: transformed SQL contains {bad!r}")
    return out


def _mgmt(method: str, path: str, body: dict | None = None) -> tuple[int, str]:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        f"{API}{path}", data=data, method=method,
        headers={"Content-Type": "application/json"} if body is not None else {},
    )
    add_surrogate_to_request(
        req, "custom.supabase", entry_name="access_token",
        allowed_hosts=["api.supabase.com"],
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return resp.status, read_response_body(resp)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:1000]


def _hosted_sql(ref: str, sql: str) -> list:
    status, body = _mgmt(
        "POST", f"/v1/projects/{ref}/database/query", {"query": sql}
    )
    if status not in (200, 201):
        raise SystemExit(f"hosted SQL failed HTTP {status}: {body[:500]}")
    return json.loads(body)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--project-ref", default=DEFAULT_REF)
    args = ap.parse_args()

    dsn = _load_local_dsn()
    local = _local_counts(dsn)
    print("local dev counts:", json.dumps(local))

    hosted_invoices = _hosted_sql(
        args.project_ref, "SELECT count(*) AS n FROM public.invoices"
    )
    if hosted_invoices and hosted_invoices[0]["n"] > 0:
        raise SystemExit(
            "hosted DB already holds invoices — refusing to re-seed. "
            "Truncate the seeded tables manually first (never auth.users)."
        )
    print("hosted guard OK: 0 invoices on hosted")

    chunks: dict[str, str] = {}
    for table in TABLES:
        chunks[table] = _transform(table, _dump_table(dsn, table))
        inserts = chunks[table].count(f"INSERT INTO public.{table} ")
        print(f"{table}: {inserts} INSERTs (local count {local[table]})")
        if inserts != local[table]:
            raise SystemExit(f"{table}: dump has {inserts} rows, local has {local[table]}")

    if args.dry_run:
        print("--- dry run: first table SQL (tenants) ---")
        print(chunks["tenants"][:2000])
        print("--- dry run done, nothing applied ---")
        return

    for table in TABLES:
        _hosted_sql(args.project_ref, chunks[table])
        print(f"applied {table}")

    hosted = _hosted_sql(
        args.project_ref,
        " UNION ALL ".join(
            f"SELECT '{t}' AS tbl, count(*) AS n FROM public.{t}" for t in TABLES
        ),
    )
    got = {row["tbl"]: row["n"] for row in hosted}
    print("hosted counts:", json.dumps(got))
    mismatched = {t: (local[t], got.get(t)) for t in TABLES if got.get(t) != local[t]}
    if mismatched:
        raise SystemExit(f"count mismatch after apply: {mismatched}")
    print("HOSTED SEED OK: all counts match local")


if __name__ == "__main__":
    main()
