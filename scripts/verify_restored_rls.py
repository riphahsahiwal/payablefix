#!/usr/bin/env python3
"""Verify RLS behaviour on a restored database (local drill, Phase 9).

``scripts/restore-drill.sh`` / ``scripts/backup-drill.sh`` verify a
restored DB as the superuser (row counts, FORCE RLS, policy count,
audit chain). Those checks pass on a database the app role cannot
use at all: ``pg_restore --no-owner --no-privileges`` does not restore
the dump's GRANTs, so the restored DB has zero table ACLs and every
app-role query fails with ``permission denied`` (demonstrated
2026-11-23, Phase 9: source dev DB app-role SELECT = true, restored
DB = false, 0 tables with ACLs). A drill that never connects as the
app role cannot catch that.

This script closes the gap. It runs LAST in the drill (after the
count / document / chain checks) against the drill database, which
the caller's cleanup trap drops afterwards:

  0. Grants gate: the app role must read the application tables and
     migration ledger while invitation hashes stay private. A missing
     grant fails loudly with the fix (re-apply
     ``scripts/db-apply-app-role-grants.sql`` after ``pg_restore``)
     instead of surfacing later as a bare ``permission denied``.
  1. App role + demo-tenant claims sees exactly its own tenant's
     invoices (counted first as superuser, so the expectation is
     measured, not hardcoded).
  2. App role + demo-tenant claims sees 0 invoices of the other
     tenant — including a probe invoice inserted into the other
     tenant as superuser by this script (the drill DB is dropped
     afterwards; the probe is deleted at the end regardless).
  3. App role + demo-tenant claims cannot INSERT into the other
     tenant (``InsufficientPrivilege``).
  4. App role with NO claims set sees 0 invoices (fail-closed
     default — a request without an identity sees nothing).

Usage:
  python3 scripts/verify_restored_rls.py <drill_db>
Exit 0 only when every check passes. The app-role DSN is read from
``DATABASE_URL`` (env first, then the repo-root ``.env``, same order
as ``scripts/seed.py``) with only its database part rewritten to
<drill_db>; it is never printed.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from uuid import UUID

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "apps" / "api" / "src"))

PGURL = "postgresql://postgres:postgres@127.0.0.1:5432"


def _read_dsn_from_env_file(key: str) -> str | None:
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            if line.startswith(f"{key}="):
                return line.split("=", 1)[1].strip()
    return None


def app_dsn_for(db: str) -> str:
    """App-role DSN for <db>: DATABASE_URL with the database rewritten."""
    dsn = os.environ.get("DATABASE_URL") or _read_dsn_from_env_file("DATABASE_URL")
    if not dsn:
        raise SystemExit("no DATABASE_URL in env or root .env (app-role DSN)")
    base, _, _ = dsn.rpartition("/")
    if not base:
        raise SystemExit("DATABASE_URL has no database part to rewrite")
    return f"{base}/{db}"


def main(argv: list[str]) -> int:
    import psycopg
    from ap_invoice.db import set_rls_context
    from psycopg.rows import dict_row

    if len(argv) != 1:
        print("usage: verify_restored_rls.py <drill_db>", file=sys.stderr)
        return 2
    db = argv[0]
    failures: list[str] = []

    def check(name: str, cond: bool, detail: str = "") -> None:
        print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")
        if not cond:
            failures.append(name)

    with psycopg.connect(f"{PGURL}/{db}", row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM public.tenants ORDER BY id")
            tenants = [r["id"] for r in cur.fetchall()]
            if len(tenants) < 2:
                print(
                    "FAIL: need >= 2 tenants for a cross-tenant check"
                    f" (found {len(tenants)})"
                )
                return 1
            t1, t2 = tenants[0], tenants[1]
            cur.execute(
                "SELECT user_id FROM public.memberships"
                " WHERE tenant_id = %s ORDER BY user_id LIMIT 1",
                (t1,),
            )
            row = cur.fetchone()
            if row is None:
                print(f"FAIL: tenant {t1} has no member to act as")
                return 1
            user_id = row["user_id"]
            cur.execute(
                "SELECT count(*) AS n FROM public.invoices WHERE tenant_id = %s",
                (t1,),
            )
            own_expected = cur.fetchone()["n"]
            # 0. Grants gate (superuser view of the app role's privileges).
            cur.execute(
                "SELECT table_name FROM information_schema.tables"
                " WHERE table_schema = 'public' AND table_type = 'BASE TABLE'"
                " ORDER BY 1"
            )
            tables = [r["table_name"] for r in cur.fetchall()]
            missing = []
            for table in tables:
                if table == "evaluation_invites":
                    continue
                cur.execute(
                    "SELECT has_table_privilege('ap_invoice_app', %s, 'SELECT')",
                    (f"public.{table}",),
                )
                if not cur.fetchone()["has_table_privilege"]:
                    missing.append(table)
            check(
                "app role can read all required application tables",
                not missing,
                f"(missing: {', '.join(missing[:5])}"
                + ("..." if len(missing) > 5 else "")
                + ")"
                if missing
                else f"({len(tables)} tables)",
            )
            if missing:
                print(
                    "FAIL: grants missing — re-apply "
                    "scripts/db-apply-app-role-grants.sql after pg_restore "
                    "(pg_restore --no-privileges does not restore GRANTs)"
                )
                return 1
            # pg_restore may remove a REVOKE as well as a GRANT. Check
            # effective access, including privileges inherited from PUBLIC.
            for table, denied in {
                "schema_migrations": "INSERT,UPDATE,DELETE,TRUNCATE",
                "revoked_tokens": "UPDATE,TRUNCATE",
                "evaluation_feedback": "UPDATE,DELETE,TRUNCATE",
                "evaluation_invites": "SELECT,INSERT,UPDATE,DELETE,TRUNCATE,TRIGGER,REFERENCES",
            }.items():
                if table in tables:
                    cur.execute(
                        "SELECT has_table_privilege('ap_invoice_app', %s, %s) AS forbidden",
                        (f"public.{table}", denied),
                    )
                    check(f"{table} restricted grants", not cur.fetchone()["forbidden"])
            if "evaluation_feedback" in tables:
                check("invitation table restored", "evaluation_invites" in tables)
                cur.execute(
                    "SELECT has_function_privilege('ap_invoice_app',"
                    " 'public.provision_trial_seat(uuid,uuid,text)', 'EXECUTE') AS internal,"
                    " has_function_privilege('ap_invoice_app',"
                    " 'public.provision_trial_membership(text,text,uuid,text)', 'EXECUTE') AS hosted,"
                    " has_table_privilege('ap_invoice_app',"
                    " 'public.evaluation_feedback', 'INSERT') AS feedback"
                )
                access = cur.fetchone()
                check("internal seat helper stays private", not access["internal"])
                check(
                    "hosted provisioning and feedback available",
                    access["hosted"] and access["feedback"],
                )
            # Probe invoice in the other tenant (superuser bypasses RLS).
            cur.execute(
                "INSERT INTO public.invoices (tenant_id, invoice_number,"
                " status, file_sha256, uploaded_by)"
                " VALUES (%s, 'INV-RLS-PROBE-1', 'uploaded',"
                " 'd' || repeat('0', 63), %s) RETURNING id",
                (t2, user_id),
            )
            probe_id = cur.fetchone()["id"]
        conn.commit()

    try:
        dsn = app_dsn_for(db)
        # 4. No claims set: fail-closed, sees nothing.
        with (
            psycopg.connect(dsn, row_factory=dict_row) as conn,
            conn.cursor() as cur,
        ):
            cur.execute("SELECT count(*) AS n FROM public.invoices")
            check("app role, no claims set: sees 0 invoices", cur.fetchone()["n"] == 0)
        # 1-3. Demo-tenant claims.
        with psycopg.connect(dsn, row_factory=dict_row) as conn:
            set_rls_context(conn, UUID(str(user_id)))
            with conn.cursor() as cur:
                cur.execute("SELECT count(*) AS n FROM public.invoices")
                own = cur.fetchone()["n"]
                check(
                    "app role, demo claims: own-tenant invoices visible",
                    own == own_expected,
                    f"(saw {own}, expected {own_expected})",
                )
                cur.execute(
                    "SELECT count(*) AS n FROM public.invoices WHERE tenant_id = %s",
                    (t2,),
                )
                check(
                    "app role, demo claims: other-tenant probe invoice denied",
                    cur.fetchone()["n"] == 0,
                )
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO public.vendors (tenant_id, name)"
                        " VALUES (%s, 'Sneaky Vendor')",
                        (t2,),
                    )
                conn.commit()
                check(
                    "app role, demo claims: cross-tenant INSERT denied",
                    False,
                    "(insert succeeded)",
                )
            except psycopg.errors.InsufficientPrivilege:
                conn.rollback()
                check(
                    "app role, demo claims: cross-tenant INSERT denied",
                    True,
                    "(InsufficientPrivilege)",
                )
    finally:
        # Remove the probe row whatever happened above (superuser).
        with (
            psycopg.connect(f"{PGURL}/{db}", autocommit=True) as conn,
            conn.cursor() as cur,
        ):
            cur.execute("DELETE FROM public.invoices WHERE id = %s", (probe_id,))

    print(
        "RLS CHECK: "
        + ("ALL PASS" if not failures else "FAILURES: " + ", ".join(failures))
    )
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
