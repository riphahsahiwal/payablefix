"""Disposable PG17 recovery drill. No provider, source DSN or archive input."""

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

import psycopg
from ap_invoice.services.audit_log import verify_chain, write_audit
from ap_invoice.storage import key_from_storage_path, supabase_storage_path
from backup_encryption import Age, CheckFailed
from backup_readiness import verify_archive_list
from psycopg.rows import dict_row
from psycopg.sql import SQL, Identifier
from release_schema import DB, RESTORED, TABLES, check_access, platform_fixture, policy
from verify_backup_set import fingerprint, verify


def seed_files(source, root):
    with source.transaction(), source.cursor(row_factory=dict_row) as cur:
        members = cur.execute(
            "SELECT tenant_id, user_id FROM public.memberships ORDER BY tenant_id"
        ).fetchall()
        assert len(members) == 2
        for number, member in enumerate(members):
            content = f"Synthetic recovery sample {number}".encode()
            digest = hashlib.sha256(content).hexdigest()
            tenant, actor, invoice = member["tenant_id"], member["user_id"], uuid4()
            uri = supabase_storage_path(tenant, invoice, digest, ".txt")
            obj = root / "originals" / key_from_storage_path(uri)
            obj.parent.mkdir(parents=True)
            obj.write_bytes(content)
            cur.execute(
                """
                INSERT INTO public.invoices (id,tenant_id,invoice_number,file_sha256,storage_path,uploaded_by)
                VALUES (%s,%s,'SYNTHETIC',%s,%s,%s)
            """,
                (invoice, tenant, digest, uri, actor),
            )
            source.row_factory = dict_row
            try:
                write_audit(
                    source, tenant, actor, "invoice_uploaded", "invoice", invoice, {}
                )
            finally:
                source.row_factory = psycopg.rows.tuple_row


def evidence(conn, names):
    tables = TABLES | (
        {"evaluation_feedback", "evaluation_invites"} if len(names) == 21 else set()
    )
    # Compare *all* synthetic rows, including ledger timestamps and revoked tokens.
    result = {}
    for name in sorted(tables):
        rows = conn.execute(
            SQL("SELECT to_jsonb(t)::text FROM public.{} AS t ORDER BY 1").format(
                Identifier(name)
            )
        )
        result[name] = rows.fetchall()
    assert len(result["invoices"]) == len(result["revoked_tokens"]) == 2
    result["identities"] = conn.execute(
        "SELECT id::text,email FROM auth.users ORDER BY id"
    ).fetchall()
    result["sequence"] = conn.execute(
        "SELECT last_value,is_called FROM public.audit_events_id_seq"
    ).fetchone()
    result["policies"] = conn.execute("""
        SELECT * FROM pg_policies WHERE schemaname='public' ORDER BY tablename,policyname
    """).fetchall()
    assert len(result["identities"]) == 2 and result["policies"]
    return result


def check_recovery(conn, root):
    rows = conn.execute(
        "SELECT id,tenant_id,storage_path,file_sha256 FROM public.invoices"
    ).fetchall()
    assert len(rows) == 2 and len({r[1] for r in rows}) == 2
    for invoice, tenant, uri, digest in rows:
        assert uri == supabase_storage_path(tenant, invoice, digest, ".txt")
        obj = root / "originals" / key_from_storage_path(uri)
        assert hashlib.sha256(obj.read_bytes()).hexdigest() == digest
        conn.row_factory = dict_row
        try:
            chain = verify_chain(conn, tenant)
            assert chain["intact"] and chain["checked"] == 2
        finally:
            conn.row_factory = psycopg.rows.tuple_row
    # Check the actual restored tenant boundary and the audit trigger.
    with conn.transaction(force_rollback=True):
        conn.execute("SET LOCAL ROLE ap_invoice_app")
        conn.execute(
            "SELECT set_config('request.jwt.claims',%s,true)",
            (json.dumps({"sub": "10000000-0000-0000-0000-000000000001"}),),
        )
        assert conn.execute(
            "SELECT tenant_id::text FROM public.invoices"
        ).fetchall() == [("20000000-0000-0000-0000-000000000001",)]
    try:
        with conn.transaction(force_rollback=True):
            conn.execute("UPDATE public.audit_events SET hash=hash")
    except psycopg.errors.RaiseException:
        pass
    else:
        raise AssertionError("Audit mutation accepted after restore")


def rehearse(source, names):
    container = os.environ.get("PG_CONTAINER", "")
    if (
        os.getenv("GITHUB_ACTIONS") != "true"
        or sys.flags.optimize
        or source.info.dbname != DB
        or source.info.host != "127.0.0.1"
        or source.info.server_version // 10000 != 17
        or not re.fullmatch("[0-9a-f]{12,64}", container)
    ):
        sys.exit("Requires the isolated Actions PostgreSQL 17 service")
    with TemporaryDirectory() as tmp:
        origin, replica = Path(tmp) / "capture", Path(tmp) / "copy"
        seed_files(source, origin)
        before = evidence(source, names)
        (origin / "identities.export").write_text(
            json.dumps(before["identities"]), encoding="utf8"
        )
        with (origin / "database.dump").open("xb") as archive:
            subprocess.run(
                [
                    "docker",
                    "exec",
                    container,
                    "pg_dump",
                    "-U",
                    "postgres",
                    "-Fc",
                    "--no-privileges",
                    "--schema=public",
                    DB,
                ],
                stdout=archive,
                check=True,
                timeout=60,
            )
        expected = fingerprint(origin)
        # Only disposable synthetic bytes and ephemeral keys enter this drill.
        tools = Age(Path(os.environ["PAYABLEFIX_AGE_DIR"]))
        key = tools.disposable()
        encrypted = Path(tmp) / "synthetic.tar.age"
        digest = tools.seal(origin, tools.recipient(key), encrypted, expected)
        recovery = Age(tools.directory)
        denied = Path(tmp) / "wrong-key"
        try:
            recovery.recover_fixture(
                encrypted, recovery.disposable(), denied, origin, expected, digest
            )
        except CheckFailed:
            assert not denied.exists()
        else:
            raise AssertionError("Unexpected recovery with unrelated key")
        recovery.recover_fixture(encrypted, key, replica, origin, expected, digest)
        del key
        verify(replica, expected)
        print(
            "PASS: disposable age encryption, wrong-key rejection and exact recovery before restore"
        )
        # Inspect the captured archive before creating the disposable restore target.
        with (replica / "database.dump").open("rb") as archive:
            listing = subprocess.run(
                ["docker", "exec", "-i", container, "pg_restore", "--list"],
                stdin=archive,
                stdout=subprocess.PIPE,
                check=True,
                timeout=60,
            ).stdout.decode("utf8")
        tables = TABLES | {"unrelated"}
        if len(names) == 21:
            tables |= {"evaluation_feedback", "evaluation_invites"}
        verify_archive_list(listing, tables)
        print(
            f"PASS: PG17 archive inventory includes {len(tables)} table data entries and the audit sequence"
        )
        # Always create a new database. If the name exists, abort without touching it.
        source.execute(
            SQL("CREATE DATABASE {} TEMPLATE template0").format(Identifier(RESTORED))
        )
        try:
            with psycopg.connect(
                host="127.0.0.1",
                port=5432,
                user="postgres",
                dbname=RESTORED,
                autocommit=True,
            ) as restored:
                platform_fixture(restored)
                identities = json.loads(
                    (replica / "identities.export").read_text(encoding="utf8")
                )
                with restored.cursor() as cur:
                    cur.executemany(
                        "INSERT INTO auth.users(id,email) VALUES (%s,%s)", identities
                    )
                with (replica / "database.dump").open("rb") as archive:
                    subprocess.run(
                        [
                            "docker",
                            "exec",
                            "-i",
                            container,
                            "pg_restore",
                            "-U",
                            "postgres",
                            "--single-transaction",
                            # Keep the target's public schema and its platform defaults.
                            # A schema-scoped pg_dump also archives CREATE SCHEMA public.
                            "--schema=public",
                            "--strict-names",
                            "--no-privileges",
                            "--no-owner",
                            "-d",
                            RESTORED,
                        ],
                        stdin=archive,
                        check=True,
                        timeout=60,
                    )
                # Platform defaults can grant access even if no source ACL was replayed.
                broad = "SELECT has_table_privilege('anon','public.schema_migrations','UPDATE')"
                assert restored.execute(broad).fetchone()[0]
                policy(files=len(names), database=RESTORED, apply=False)
                assert restored.execute(broad).fetchone()[0]
                policy(files=len(names), database=RESTORED)
                check_access(restored, names)
                assert evidence(restored, names) == before, "Restored state differs"
                check_recovery(restored, replica)
        finally:
            source.execute(SQL("DROP DATABASE {}").format(Identifier(RESTORED)))
        assert evidence(source, names) == before, "Drill changed source state"
        check_access(source, names)
        print(
            f"PASS: PG17 {len(names)} files restored, 2 identities, 2 originals, 2 audit chains, "
            "revocations, policies, ledger and source verified. Disposable copy removed."
        )
