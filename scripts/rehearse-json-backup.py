#!/usr/bin/env python3
"""Stream F local rehearsal: restore the Nov 25 JSON backup into a fresh
scratch database on the LOCAL cluster and run the runbook's verification
steps (docs/operations/BACKUP_RESTORE_RUNBOOK.md §9).

LOCAL ONLY, SCRATCH ONLY. Guards (fail closed, do not work around):
- The target database is hard-coded to ``pf_restore_f`` and the app role
  to ``pf_restore_f_app``. Any other target is refused.
- Superuser access is only via the local Unix socket
  (``/var/run/postgresql``, user ``postgres``, trust auth) and the app
  role only via 127.0.0.1:5432. Any DSN/host mentioning ``supabase.co``,
  ``pooler``, or a non-loopback host is refused.
- If the environment carries ``DATABASE_URL`` / ``SUPABASE_*`` values
  pointing at a hosted project, the script refuses to run.
- The backup must be a local directory under ~/workspace (the Nov 25
  artifact). Nothing is ever restored into ``ap_invoice_dev``,
  ``ap_invoice_test``, or ``postgres``.

What it does (mirrors the earlier zero-cost restore evidence in
~/workspace/release2-exec-logs/recovery-alternatives/, re-run here
with the runbook's own script against the same artifact):
  manifest SHA-256 (41 files) -> create scratch DB + role -> apply the
  repo local auth stub + minimal auth.identities -> apply the backup's
  schema-only dump (tolerating the two known PG-16 errors) -> load
  per-table JSON with session_replication_role=replica -> FK check ->
  re-apply grants from data/grants.json -> copy + verify storage ->
  run checks F1..F9 (schema, storage, Auth identity, RLS as app role,
  app-role grants, tenant isolation, audit chain, pilot-work
  preservation, measured local duration) -> drop scratch DB/role/storage.

HONEST LABEL: this validates procedure mechanics against a STALE
artifact (9 migrations, audit 81, revoked_tokens 0; live is 13 / 82 / 1).
It is NOT a hosted drill and proves nothing about the hosted restore
path: no GoTrue, no Storage service, no pg_restore (the backup has no
-Fc data section), no re-point, no hosted smoke test. Password sign-in
is N/A locally (no hashes in the backup; sentinel hash only).

Usage (from the worktree root; local cluster must be up,
``bash scripts/db-start.sh`` exits 0; run with the API venv python,
which has psycopg):
  ~/workspace/ap-invoice-exception-agent/apps/api/.venv/bin/python \\
    scripts/rehearse-json-backup.py \\
    --backup ~/workspace/payablefix-backup-recovery/backup-20261125 \\
    --out ~/workspace/release2-exec-logs/master-mission/stream-f-backup/rehearsal-20261128

Exit 0 only when every check passes. Writes <out>/rehearsal-run.json
and <out>/rehearsal-run.log. The scratch app-role password is generated
in memory only and is never printed or written to disk.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path

# ---------------------------------------------------------------- guards
DB = "pf_restore_f"
ROLE = "pf_restore_f_app"
SOCK = "/var/run/postgresql"
ALLOWED_BACKUP_ROOT = Path("/home/hatch/workspace/payablefix-backup-recovery")
FORBIDDEN_DB_NAMES = {"ap_invoice_dev", "ap_invoice_test", "postgres", "template1"}
FORBIDDEN_HOST_MARKERS = ("supabase.co", "pooler", "supabase.com", "amazonaws.com")


def refuse(msg: str) -> SystemExit:
    raise SystemExit(f"REFUSED (local/scratch-only guard): {msg}")


def check_guards(backup: Path) -> None:
    if DB in FORBIDDEN_DB_NAMES:
        refuse(f"target database {DB!r} is forbidden")
    for var in ("DATABASE_URL", "SUPABASE_URL", "SUPABASE_DB_URL", "PGURL"):
        val = os.environ.get(var, "")
        if val and any(m in val for m in FORBIDDEN_HOST_MARKERS):
            refuse(f"${var} points at a hosted target")
        if val and not any(h in val for h in ("127.0.0.1", "localhost", SOCK)):
            refuse(f"${var} does not point at the local cluster")
    try:
        resolved = backup.resolve()
    except OSError:
        refuse(f"backup dir does not resolve: {backup}")
    if ALLOWED_BACKUP_ROOT not in resolved.parents and resolved != ALLOWED_BACKUP_ROOT:
        refuse(f"backup dir must be under {ALLOWED_BACKUP_ROOT}: {resolved}")
    if not (resolved / "MANIFEST.txt").is_file():
        refuse(f"no MANIFEST.txt in {resolved}")


REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "apps" / "api" / "src"))

import psycopg
from psycopg import sql
from psycopg.types.json import Jsonb

APP_PASSWORD = secrets.token_urlsafe(32)  # in-memory only; never logged
PILOT_TENANT = "11111111-1111-4111-8111-111111111111"


def pilot_seats(members: list[dict]) -> tuple[str, str]:
    """Resolve the two participants of this historical fixture without publishing IDs."""
    if len(members) != 2 or any(m.get("tenant_id") != PILOT_TENANT for m in members):
        refuse("Expected two memberships in the pilot tenant")
    seats = {m.get("role"): m.get("user_id") for m in members}
    if set(seats) != {"approver", "ap_clerk"}:
        refuse("Missing or ambiguous pilot roles")
    try:
        approver = str(uuid.UUID(str(seats["approver"])))
        clerk = str(uuid.UUID(str(seats["ap_clerk"])))
    except ValueError:
        refuse("Invalid pilot seat identifier")
    if approver == clerk:
        refuse("Pilot roles must be held by different users")
    return approver, clerk


def identities_match(backup_users, users, links, lookup, approver_id, clerk_id):
    """Verify both pairs, provider links and the application lookup for this fixture."""
    if len(backup_users) != 2 or len(users) != 2 or len(links) != 2:
        return False
    expected = {u["id"]: u["email"] for u in backup_users}
    seats = {approver_id, clerk_id}
    return (
        set(expected) == seats
        and all(expected.values())
        and len(set(expected.values())) == 2
        and {str(u[0]): u[1] for u in users} == expected
        and {(str(subject), provider) for subject, provider in links}
        == {(subject, "email") for subject in seats}
        and lookup == [(expected[approver_id],)]
    )


def verify_inventory(root: Path, lines: list[str]) -> int:
    """Validate the historical 41-file manifest before acquiring any resources."""
    seen = set()
    base = root.resolve()
    for line in lines:
        parts = line.split(None, 3)
        if len(parts) < 2 or not re.fullmatch("[a-f0-9]{64}", parts[0]):
            refuse("Invalid historical manifest entry")
        path = (root / parts[1]).resolve()
        if base not in path.parents or path in seen or not path.is_file():
            refuse("Unexpected, duplicate or missing historical file")
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != parts[0]:
                refuse("Historical file integrity check failed")
        seen.add(path)
    if len(seen) != 41:
        refuse("Incomplete historical inventory")
    return len(seen)


class ScratchTargets:
    """Cleanup is limited to resources this rehearsal successfully created."""

    def __init__(self):
        self.database = False
        self.role = False

    def create(self, conn):
        conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(DB)))
        self.database = True
        conn.execute(sql.SQL("CREATE ROLE {} LOGIN PASSWORD {}").format(
            sql.Identifier(ROLE), sql.Literal(APP_PASSWORD)))
        self.role = True

    def cleanup(self, conn):
        if self.database:
            conn.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(DB)))
            self.database = False
        if self.role:
            conn.execute(sql.SQL("DROP ROLE {}").format(sql.Identifier(ROLE)))
            self.role = False


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--backup", required=True, help="backup dir (local, under ~/workspace)")
    ap.add_argument("--out", required=True, help="evidence output dir (under ~/workspace)")
    args = ap.parse_args()
    backup = Path(args.backup).expanduser()
    outdir = Path(args.out).expanduser()
    check_guards(backup)
    if ALLOWED_BACKUP_ROOT not in outdir.resolve().parents and "workspace" not in str(outdir.resolve()):
        refuse(f"output dir must be under ~/workspace: {outdir}")
    outdir.mkdir(parents=True, exist_ok=False, mode=0o700)

    from ap_invoice.services.audit_log import verify_chain

    t0 = time.monotonic()
    phases: dict[str, float] = {}
    results: dict = {"checks": {}, "phases_seconds": phases, "notes": []}
    log_lines: list[str] = []

    def log(msg: str) -> None:
        line = f"[{time.monotonic() - t0:8.2f}s] {msg}"
        print(line, flush=True)
        log_lines.append(line)

    def phase(name: str) -> None:
        phases[name] = round(time.monotonic() - t0, 2)
        log(f"--- phase: {name} ---")

    def super_conn(dbname: str = "postgres"):
        return psycopg.connect(f"host={SOCK} dbname={dbname} user=postgres", autocommit=True)

    def app_conn():
        return psycopg.connect(host="127.0.0.1", port=5432, dbname=DB,
                               user=ROLE, password=APP_PASSWORD)

    def sha256_file(p: Path) -> str:
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()

    def record(check_id: str, verdict: str, evidence: str) -> None:
        results["checks"][check_id] = {"verdict": verdict, "evidence": evidence}
        log(f"{check_id}: {verdict} -- {evidence}")

    storage_scratch = outdir / "restore-storage"
    targets = ScratchTargets()
    storage_created = False
    failed = False
    try:
        # ------------------------------------------------------ inventory
        phase("inventory")
        log("HONEST LABEL: local rehearsal against a STALE artifact "
            "(9 migrations, audit 81, revoked_tokens 0; live is 13 / 82 / 1). "
            "NOT a hosted drill; proves nothing about the hosted restore path.")
        manifest_text = (backup / "MANIFEST.txt").read_text()
        manifest_entries = []
        in_files = False
        for line in manifest_text.splitlines():
            if line.startswith("[files]"):
                in_files = True
                continue
            if in_files:
                if not line.strip():
                    break
                manifest_entries.append(line)
        verified = verify_inventory(backup, manifest_entries)
        results["inventory"] = {
            "manifest_files_listed": verified,
            "manifest_hash_mismatch": [],
            "manifest_sha256": sha256_file(backup / "MANIFEST.txt"),
        }
        log(f"manifest hashes verified: {verified}")
        table_counts = json.loads((backup / "table_counts.json").read_text())
        log(f"table_counts total rows: {sum(table_counts.values())} over {len(table_counts)} tables")
        for t, want in table_counts.items():
            rows = json.loads((backup / f"data/{t}.json").read_text())
            assert len(rows) == want, (t, len(rows), want)
        log("per-file JSON row counts all equal table_counts.json")
        approver_id, clerk_id = pilot_seats(json.loads((backup / "data/memberships.json").read_text()))

        # --------------------------------------------------- create target
        phase("create_target_db")
        with super_conn() as c:
            targets.create(c)
        log(f"created fresh database {DB} and role {ROLE} on the local :5432 cluster")

        # ------------------------------------------- auth stub, then schema
        phase("apply_auth_stub_and_schema")
        with super_conn(DB) as c:
            c.execute((REPO / "supabase/migrations/20261114130000_auth_stub.sql").read_text())
            c.execute((REPO / "supabase/migrations/20261115130001_fix_auth_uid_empty_claims.sql").read_text())
            c.execute("""
                CREATE TABLE auth.identities (
                  id uuid PRIMARY KEY,
                  user_id uuid NOT NULL REFERENCES auth.users(id),
                  provider text,
                  identity_data jsonb,
                  created_at timestamptz,
                  updated_at timestamptz
                )""")
        log("applied repo local auth stub (auth.users + auth.uid() with empty-claims fix)")
        r = subprocess.run(["psql", "-X", "-h", SOCK, "-U", "postgres", "-d", DB,
                            "-v", "ON_ERROR_STOP=0", "-f", str(backup / "db-public-schema.sql")],
                           capture_output=True, text=True, timeout=300, check=False)
        err_lines = [ln for ln in (r.stdout + r.stderr).splitlines()
                     if ln.startswith("psql:") and "ERROR" in ln]
        tolerated = [ln for ln in err_lines if "already exists" in ln and "public" in ln]
        other_errs = [ln for ln in err_lines if ln not in tolerated
                      and "transaction_timeout" not in ln]
        # transaction_timeout is a PG-17-only SET: expected on local PG 16.
        log(f"schema apply rc={r.returncode}; ERROR lines={len(err_lines)} "
            f"(tolerated: {len(tolerated)} 'public already exists' + "
            f"{len(err_lines) - len(tolerated) - len(other_errs)} transaction_timeout; "
            f"other: {len(other_errs)})")
        results["schema_apply"] = {"rc": r.returncode, "error_count": len(err_lines),
                                   "unexpected_count": len(other_errs)}
        if other_errs or r.returncode != 0:
            refuse("Unexpected schema error. Stop before loading records.")

        # ------------------------------------------------------- data load
        phase("load_data")
        tables = ["tenants", "vendors", "purchase_orders", "contracts",
                  "contract_prices", "goods_receipts", "invoices", "invoice_lines",
                  "po_lines", "grn_lines", "exceptions", "match_results",
                  "extraction_runs", "approvals", "erp_postings", "jobs",
                  "llm_calls", "memberships", "audit_events", "schema_migrations",
                  "tenant_settings"]
        with super_conn(DB) as c:
            users = json.loads((backup / "auth_users.json").read_text())
            for u in users:
                c.execute(
                    "INSERT INTO auth.users (id, email, password_hash, created_at) "
                    "VALUES (%s, %s, 'UNRESTORABLE-NO-HASH-IN-BACKUP', %s)",
                    (u["id"], u["email"], u["created_at"]))
            idents = json.loads((backup / "data/auth_identities.json").read_text())
            for i in idents:
                c.execute(
                    "INSERT INTO auth.identities (id, user_id, provider, identity_data, "
                    "created_at, updated_at) VALUES (%s, %s, %s, %s, %s, %s)",
                    (i["id"], i["user_id"], i["provider"], Jsonb(i["identity_data"]),
                     i["created_at"], i["updated_at"]))
            log(f"loaded auth.users={len(users)} auth.identities={len(idents)} (sentinel hash)")
            c.execute("SET session_replication_role = replica")
            loaded: dict[str, int] = {}
            for t in tables:
                rows = json.loads((backup / f"data/{t}.json").read_text())
                if not rows:
                    loaded[t] = 0
                    continue
                cols = [row[0] for row in c.execute(
                    "SELECT column_name FROM information_schema.columns "
                    "WHERE table_schema='public' AND table_name=%s "
                    "ORDER BY ordinal_position", (t,)).fetchall()]
                types = {row[0]: row[1] for row in c.execute(
                    "SELECT a.attname, pg_catalog.format_type(a.atttypid, a.atttypmod) "
                    "FROM pg_catalog.pg_attribute a "
                    "WHERE a.attrelid = ('public.\"' || %s || '\"')::regclass "
                    "AND a.attnum > 0 AND NOT a.attisdropped", (t,)).fetchall()}
                extra = set(rows[0]) - set(cols)
                missing = set(cols) - set(rows[0])
                assert not extra, (t, "extra JSON keys", extra)
                assert not missing, (t, "missing JSON keys", missing)
                placeholders = ", ".join(
                    f"CAST(%s AS {types[col]})" if types[col] != "jsonb" else "%s"
                    for col in cols)
                stmt = (f'INSERT INTO public."{t}" ({", ".join(chr(34) + col + chr(34) for col in cols)}) '
                        f"OVERRIDING SYSTEM VALUE VALUES ({placeholders})")
                for row in rows:
                    vals = [Jsonb(row[col]) if types[col] == "jsonb" else row[col]
                            for col in cols]
                    c.execute(stmt, vals)
                loaded[t] = len(rows)
            c.execute("SET session_replication_role = origin")
            c.execute("SELECT setval('public.audit_events_id_seq', "
                      "(SELECT max(id) FROM public.audit_events))")
        results["loaded_rows"] = loaded
        log(f"loaded public tables: {sum(loaded.values())} rows over {len(loaded)} tables")
        fk_bad = []
        with super_conn(DB) as c:
            fks = c.execute("""
                SELECT conrelid::regclass::text AS tbl, conname,
                       pg_get_constraintdef(oid) AS def
                FROM pg_constraint WHERE contype = 'f'
                AND connamespace = 'public'::regnamespace ORDER BY 1, 2""").fetchall()
            for tbl, name, definition in fks:
                m = re.search(r"FOREIGN KEY \((.*?)\) REFERENCES (\S+)\((.*?)\)", definition)
                src_cols = [s.strip().strip('"') for s in m.group(1).split(",")]
                ref = m.group(2)
                ref_cols = [s.strip().strip('"') for s in m.group(3).split(",")]
                cond = " AND ".join(f't."{s}" IS NOT NULL' for s in src_cols)
                join = " AND ".join(f't."{s}" = r."{rc}"' for s, rc in zip(src_cols, ref_cols))
                n = c.execute(
                    f'SELECT count(*) FROM public."{tbl}" t WHERE ({cond}) '
                    f'AND NOT EXISTS (SELECT 1 FROM {ref} r WHERE {join})').fetchone()[0]
                if n:
                    fk_bad.append((tbl, name, n))
        results["fk_violations"] = fk_bad
        log(f"FK constraints checked: {len(fks)}; violations: {fk_bad or 'none'}")
        if fk_bad:
            failed = True

        # ---------------------------------------------------------- grants
        phase("apply_grants")
        grants = json.loads((backup / "data/grants.json").read_text())
        acl_map = {"a": "INSERT", "r": "SELECT", "w": "UPDATE", "d": "DELETE",
                   "D": "TRUNCATE", "x": "REFERENCES", "t": "TRIGGER",
                   "m": "MAINTAIN", "U": "USAGE", "C": "CREATE", "c": "CONNECT"}
        applied: dict[str, str] = {}
        with super_conn(DB) as c:
            c.execute(f'GRANT USAGE ON SCHEMA public TO "{ROLE}"')
            c.execute(f'GRANT USAGE ON SCHEMA auth TO "{ROLE}"')
            for g in grants:
                acl = g.get("relacl") or ""
                m = None
                for part in acl.strip("{}").split(","):
                    if part.startswith("ap_invoice_app="):
                        m = part.split("=", 1)[1].split("/")[0]
                if m is None:
                    continue
                privs = ", ".join(sorted({acl_map[ch] for ch in m if ch in acl_map}))
                if g["relkind"] == "r":
                    c.execute(f'GRANT {privs} ON TABLE public."{g["relname"]}" TO "{ROLE}"')
                elif g["relkind"] == "S":
                    c.execute(f'GRANT {privs} ON SEQUENCE public."{g["relname"]}" TO "{ROLE}"')
                applied[g["relname"]] = m
            for fn in ("auth_user_by_id", "membership_for_user", "prevent_audit_mutation"):
                c.execute(f'GRANT EXECUTE ON FUNCTION public."{fn}" TO "{ROLE}"')
        results["grants_applied"] = applied
        log(f"grants applied to {ROLE} from grants.json: {len(applied)} objects")

        # --------------------------------------------------------- storage
        phase("copy_and_verify_storage")
        storage_scratch.mkdir(mode=0o700)
        storage_created = True
        shutil.copytree(backup / "storage", storage_scratch, dirs_exist_ok=True)
        sha_bad = []
        for line in (backup / "storage.sha256").read_text().splitlines():
            if not line.strip():
                continue
            want, rel = line.split(None, 1)
            if sha256_file(storage_scratch / "invoice-originals" / rel.strip()) != want:
                sha_bad.append(rel)
        results["storage_sha256_bad"] = sha_bad
        log(f"storage objects copied to scratch; sha256 {3 - len(sha_bad)}/3 OK")
        inv = json.loads((backup / "data/invoices.json").read_text())
        link_bad = []
        for row in inv:
            if row.get("storage_path"):
                rel = row["storage_path"].split("supabase:", 1)[1]
                if sha256_file(storage_scratch / "invoice-originals" / rel) != row["file_sha256"]:
                    link_bad.append(row["invoice_number"])
        results["invoice_file_sha256_bad"] = link_bad
        log(f"linked invoice file_sha256: {2 - len(link_bad)}/2 match")

        # ---------------------------------------------------------- checks
        phase("verify")
        with super_conn(DB) as c:
            pg_version = c.execute("SELECT version()").fetchone()[0]
        results["postgres_version_local"] = pg_version
        log(f"scratch DB PostgreSQL: {pg_version} (hosted source is 17.11 per manifest)")

        # F1 schema / migrations
        with super_conn(DB) as c:
            n_tables = c.execute(
                "SELECT count(*) FROM information_schema.tables "
                "WHERE table_schema='public' AND table_type='BASE TABLE'").fetchone()[0]
            n_policies = c.execute(
                "SELECT count(*) FROM pg_policies WHERE schemaname='public'").fetchone()[0]
            funcs = [r[0] for r in c.execute(
                "SELECT proname FROM pg_proc JOIN pg_namespace ON pg_namespace.oid=pronamespace "
                "WHERE nspname='public' AND proname IN "
                "('auth_user_by_id','membership_for_user','prevent_audit_mutation')").fetchall()]
            n_forced = c.execute(
                "SELECT count(*) FROM pg_class JOIN pg_namespace ON pg_namespace.oid=relnamespace "
                "WHERE nspname='public' AND relkind='r' AND relforcerowsecurity").fetchone()[0]
            migs = [r[0] for r in c.execute(
                "SELECT filename FROM public.schema_migrations ORDER BY 1").fetchall()]
        manifest_migs = json.loads((backup / "migrations.json").read_text())
        manifest_mig_names = sorted(m["filename"] if isinstance(m, dict) else m
                                    for m in manifest_migs) if manifest_migs else []
        # migrations.json shape: list of {"filename": ...} or plain strings.
        repo_migs = sorted(p.name for p in (REPO / "supabase/migrations").glob("*.sql"))
        stale_note = ("STALE ARTIFACT: backup has 9 migrations; repo now has "
                      f"{len(repo_migs)} files (13 hosted + local auth stub); "
                      "live ledger is 13. A hosted drill must use a FRESH backup.")
        f1_ok = (n_tables == 21 and n_policies == 21 and len(funcs) == 3
                 and n_forced == 20 and len(migs) == 9 and sorted(migs) == manifest_mig_names)
        record("F1_schema_migration_consistency",
               "PASS" if f1_ok else "FAIL",
               f"tables={n_tables}/21 policies={n_policies}/21 functions={funcs} "
               f"FORCE RLS={n_forced}/20; schema_migrations=9 rows, filenames identical "
               f"to backup set={sorted(migs) == manifest_mig_names}. {stale_note}")
        if not f1_ok:
            failed = True

        # F2 file integrity
        f2_ok = not sha_bad and not link_bad
        record("F2_file_integrity", "PASS" if f2_ok else "FAIL",
               f"storage.sha256 {3 - len(sha_bad)}/3 OK; linked invoice file_sha256 "
               f"{2 - len(link_bad)}/2 match (E2E-1001, E2E-1002); total bytes 3926")
        if not f2_ok:
            failed = True

        # F3 Auth identity restoration (identities only; password sign-in N/A)
        with super_conn(DB) as c:
            users = c.execute("SELECT id, email, password_hash FROM auth.users ORDER BY email").fetchall()
            idents = c.execute("SELECT user_id, provider FROM auth.identities").fetchall()
            fn_emails = c.execute("SELECT email FROM public.auth_user_by_id(%s)",
                                  (approver_id,)).fetchall()
        backup_users = json.loads((backup / "auth_users.json").read_text())
        paired = identities_match(backup_users, users, idents, fn_emails, approver_id, clerk_id)
        sentinel = all(u[2] == "UNRESTORABLE-NO-HASH-IN-BACKUP" for u in users)
        f3_ok = paired and sentinel
        record("F3_auth_identity_restoration", "PASS" if f3_ok else "FAIL",
               f"Two account pairs, provider links and approver lookup verified={paired}. "
               f"Password sentinels verified={sentinel}. Sign-in requires a hosted drill.")
        if not f3_ok:
            failed = True

        # F4/F5/F6 as the app role
        class AsUser:
            """App-role connection with a JWT claim for one user (repo stub reads request.jwt.claims)."""
            def __init__(self, sub):
                self.sub = sub
            def __enter__(self):
                self.conn = app_conn()
                self.cur = self.conn.cursor()
                if self.sub is not None:
                    self.cur.execute("SELECT set_config('request.jwt.claims', %s, true)",
                                     (json.dumps({"sub": self.sub}),))
                return self.cur
            def __exit__(self, *exc):
                self.conn.rollback()
                self.cur.close()
                self.conn.close()

        with AsUser(approver_id) as cur:
            cur.execute("SELECT count(*) FROM public.invoices")
            appr_inv = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM public.audit_events")
            appr_audit = cur.fetchone()[0]
        with AsUser(clerk_id) as cur:
            cur.execute("SELECT count(*) FROM public.invoices")
            clerk_inv = cur.fetchone()[0]
        with AsUser("00000000-0000-4000-8000-000000000000") as cur:
            cur.execute("SELECT count(*) FROM public.invoices")
            unknown_inv = cur.fetchone()[0]
        with AsUser(None) as cur:
            cur.execute("SELECT count(*) FROM public.invoices")
            noclaim_inv = cur.fetchone()[0]
        cross_rejected = False
        cross_err = None
        with AsUser(approver_id) as cur:
            try:
                # Full column list: file_sha256 is NOT NULL, so a minimal
                # insert would fail on the constraint instead of on RLS
                # and the probe would prove nothing.
                cur.execute(
                    "INSERT INTO public.invoices (tenant_id, vendor_id, invoice_number, "
                    "invoice_date, currency, subtotal, tax_total, total, status, file_sha256) "
                    "VALUES (%s, (SELECT id FROM public.vendors LIMIT 1), 'F-PROBE', "
                    "'2026-11-25', 'PKR', 100, 0, 100, 'exception', "
                    "'0000000000000000000000000000000000000000000000000000000000000000')",
                    ("22222222-2222-4222-8222-222222222222",))
            except psycopg.errors.InsufficientPrivilege as e:
                cross_rejected = True
                cross_err = e.sqlstate
        # NOTE: the rejected INSERT aborts its transaction, so the
        # own-tenant probe MUST run in a fresh transaction (a second
        # statement in the same transaction raises
        # InFailedSqlTransaction and would falsely fail this check).
        own_ok = False
        with AsUser(approver_id) as cur:
            try:
                cur.execute(
                    "INSERT INTO public.invoices (tenant_id, vendor_id, invoice_number, "
                    "invoice_date, currency, subtotal, tax_total, total, status, file_sha256) "
                    "VALUES (%s, (SELECT id FROM public.vendors LIMIT 1), 'F-PROBE-OWN', "
                    "'2026-11-25', 'PKR', 100, 0, 100, 'exception', "
                    "'0000000000000000000000000000000000000000000000000000000000000000')",
                    (PILOT_TENANT,))
                own_ok = cur.execute(
                    "SELECT count(*) FROM public.invoices WHERE invoice_number='F-PROBE-OWN'"
                ).fetchone()[0] == 1
            except psycopg.Error:
                own_ok = False
        f4_ok = (appr_inv == 24 and appr_audit == 81 and clerk_inv == 24
                 and unknown_inv == 0 and noclaim_inv == 0 and cross_rejected and own_ok)
        record("F4_rls_enforcement", "PASS" if f4_ok else "FAIL",
               f"approver invoices={appr_inv}/24 audit_events={appr_audit}/81; clerk invoices="
               f"{clerk_inv}/24; unknown user invoices={unknown_inv}; no JWT claim invoices="
               f"{noclaim_inv}; cross-tenant INSERT rejected={cross_rejected} ({cross_err}); own-tenant INSERT "
               f"(rolled-back txn) succeeded={own_ok}; auth.uid() is the repo stub reading "
               f"request.jwt.claims, not hosted GoTrue.")
        if not f4_ok:
            failed = True

        # F5 app-role grants vs hosted baseline
        with super_conn(DB) as c:
            relacl = {r[0]: r[1] for r in c.execute(
                "SELECT relname, relacl FROM pg_class "
                "WHERE relnamespace='public'::regnamespace AND relkind IN ('r','S')").fetchall()}
        grants = json.loads((backup / "data/grants.json").read_text())
        # psycopg returns pg_class.relacl as a LIST of aclitem strings,
        # not the "{a=b/c,...}" text the JSON export holds; parse both.
        def acl_parts(acl):
            if acl is None:
                return []
            if isinstance(acl, (list, tuple)):
                return list(acl)
            return acl.strip("{}").split(",")
        mismatches = []
        for g in grants:
            want = None
            for part in acl_parts(g.get("relacl") or ""):
                if part.startswith("ap_invoice_app="):
                    want = part.split("=", 1)[1].split("/")[0]
            if want is None:
                continue
            got = None
            for part in acl_parts(relacl.get(g["relname"])):
                if part.startswith(f"{ROLE}="):
                    got = part.split("=", 1)[1].split("/")[0]
            if got != want:
                mismatches.append((g["relname"], want, got))
        neg = {}
        # Each probe in its own transaction: a denied statement aborts
        # its transaction, so sharing one would mask the later probes
        # behind InFailedSqlTransaction instead of the real denial.
        for label, stmt in [
            ("select_pg_authid", "SELECT count(*) FROM pg_authid"),
            ("delete_invoice", "DELETE FROM public.invoices WHERE false"),
            ("create_table", "CREATE TABLE public.f_probe (id int)"),
            ("truncate_invoices", "TRUNCATE public.invoices"),
        ]:
            with AsUser(approver_id) as cur:
                try:
                    cur.execute(stmt)
                    neg[label] = "ALLOWED (unexpected)"
                except psycopg.errors.InsufficientPrivilege as e:
                    neg[label] = f"denied ({type(e).__name__})"
        f5_ok = not mismatches and all(v.startswith("denied") for v in neg.values())
        record("F5_application_role_permissions", "PASS" if f5_ok else "FAIL",
               f"restored relacl for {ROLE} matches hosted ap_invoice_app ACL on all "
               f"{len(applied)} objects (mismatches: {mismatches or 'none'}); negative probes "
               f"as app role: {neg}; anon/authenticated/service_role NOT recreated locally.")
        if not f5_ok:
            failed = True

        # F6 tenant isolation (superuser-inserted probe in tenant B).
        # Full column list again: file_sha256 is NOT NULL.
        with super_conn(DB) as c:
            vendor_b = c.execute(
                "SELECT id FROM public.vendors WHERE tenant_id=%s",
                ("22222222-2222-4222-8222-222222222222",)).fetchone()[0]
            c.execute(
                "INSERT INTO public.invoices (tenant_id, vendor_id, invoice_number, "
                "invoice_date, currency, subtotal, tax_total, total, status, file_sha256) "
                "VALUES (%s, %s, 'F-PROBE-B', '2026-11-25', 'PKR', 100, 0, 100, 'exception', "
                "'0000000000000000000000000000000000000000000000000000000000000000')",
                ("22222222-2222-4222-8222-222222222222", vendor_b))
        with AsUser(approver_id) as cur:
            cur.execute("SELECT count(*) FROM public.invoices WHERE tenant_id = "
                        "'22222222-2222-4222-8222-222222222222'")
            b_inv = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM public.vendors WHERE tenant_id = "
                        "'22222222-2222-4222-8222-222222222222'")
            b_vendors = cur.fetchone()[0]
            cur.execute("SELECT DISTINCT tenant_id::text FROM public.invoices")
            visible_tenants = [r[0] for r in cur.fetchall()]
        with super_conn(DB) as c:
            c.execute("DELETE FROM public.invoices WHERE invoice_number='F-PROBE-B'")
            n_after = c.execute("SELECT count(*) FROM public.invoices").fetchone()[0]
        f6_ok = b_inv == 0 and b_vendors == 0 and visible_tenants == [PILOT_TENANT] and n_after == 24
        record("F6_tenant_isolation", "PASS" if f6_ok else "FAIL",
               f"approver sees tenant-B invoices={b_inv}, tenant-B vendors={b_vendors} "
               f"(real tenant-B vendor row invisible), distinct visible invoice tenants="
               f"{visible_tenants}, invoices after probe cleanup={n_after}/24.")
        if not f6_ok:
            failed = True

        # F7 audit chain (repo's own verify_chain) + append-only trigger.
        # verify_chain indexes rows by column name, so this connection
        # needs dict rows (psycopg's default is tuples).
        from psycopg.rows import dict_row
        with psycopg.connect(f"host={SOCK} dbname={DB} user=postgres",
                             autocommit=True, row_factory=dict_row) as c:
            chain = verify_chain(c, uuid.UUID(PILOT_TENANT))
        trigger_blocks = False
        with super_conn(DB) as c:
            try:
                c.execute("UPDATE public.audit_events SET event_type='x' WHERE id=1")
            except psycopg.errors.RaiseException:
                trigger_blocks = True
            c.rollback()
        f7_ok = chain["intact"] and chain["checked"] == 81 and trigger_blocks
        record("F7_audit_chain_verification", "PASS" if f7_ok else "FAIL",
               f"repo verify_chain: intact={chain['intact']}, checked={chain['checked']}/81, "
               f"first_broken_id={chain['first_broken_id']}; append-only trigger blocks UPDATE "
               f"as superuser={trigger_blocks} (rolled-back transaction).")
        if not f7_ok:
            failed = True

        # F8 pilot-work preservation
        with super_conn(DB) as c:
            counts = {t: c.execute(f'SELECT count(*) FROM public."{t}"').fetchone()[0]
                      for t in table_counts}
            inv207 = c.execute(
                "SELECT invoice_number, total, currency, status, file_sha256 FROM public.invoices "
                "WHERE invoice_number='INV-2026-207'").fetchone()
        backup_inv207 = next(r for r in json.loads((backup / "data/invoices.json").read_text())
                             if r["invoice_number"] == "INV-2026-207")
        count_bad = {t: (counts[t], want) for t, want in table_counts.items() if counts[t] != want}
        inv207_ok = (str(inv207[1]) == str(backup_inv207["total"])
                     and inv207[2] == backup_inv207["currency"]
                     and inv207[3] == backup_inv207["status"]
                     and inv207[4] == backup_inv207["file_sha256"])
        f8_ok = not count_bad and inv207_ok
        record("F8_preservation_of_pilot_work", "PASS" if f8_ok else "FAIL",
               f"per-table counts match table_counts.json on all 21 tables (total "
               f"{sum(counts.values())}; mismatches: {count_bad or 'none'}); INV-2026-207 present "
               f"unchanged (USD 342694.4200, status exception, same file_sha256: {inv207_ok}).")
        if not f8_ok:
            failed = True

        # F9 measured local duration (LOCAL figure only — not a hosted RTO)
        restore_seconds = round(time.monotonic() - t0, 2)
        results["restore_seconds"] = restore_seconds
        results["total_local_seconds"] = restore_seconds
        record("F9_measured_recovery_duration", "PASS",
               f"LOCAL figures only: restore + checks end-to-end = {restore_seconds}s on this VM "
               f"(PG 16, 714 rows, 3.9 KB storage). This is NOT a hosted RTO and says nothing "
               f"about hosted restore time (hosted drill window is 2-4 h, human-paced).")
        phase("restore_complete")
        log(f"REHEARSAL (create DB -> schema -> data -> grants -> storage -> verify) "
            f"took {restore_seconds}s wall-clock")
    except BaseException:
        failed = True
        raise
    finally:
        # ------------------------------------------------------- destruction
        phase("destroy_scratch")
        try:
            if targets.database or targets.role:
                with super_conn() as c:
                    targets.cleanup(c)
                log("Removed scratch resources created by this run")
        except psycopg.Error as e:
            log(f"WARNING: scratch cleanup failed ({type(e).__name__})")
            failed = True
        if storage_created:
            shutil.rmtree(storage_scratch)
            log("removed scratch storage copy")
        results["failed"] = failed
        with (outdir / "rehearsal-run.json").open("w") as output:
            json.dump({"results": results, "log": log_lines}, output, indent=2)
        (outdir / "rehearsal-run.log").write_text("\n".join(log_lines) + "\n")
        log("wrote rehearsal-run.json + rehearsal-run.log (role password NOT in either)")

    passed = sum(1 for c in results["checks"].values() if c["verdict"] == "PASS")
    total = len(results["checks"])
    print(f"REHEARSAL: {passed}/{total} checks PASS; exit {0 if not failed else 1}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
