"""Disposable staging only. No externally configurable data URLs or production credentials."""

import os
import pwd
import re
import runpy
import secrets
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from uuid import UUID

import httpx
import jwt
import psycopg
from psycopg import sql

BASE = {
    "PATH": "/app/.venv/bin:/usr/lib/postgresql/17/bin:/usr/local/bin:/usr/sbin:/usr/bin:/bin",
    "LANG": "C.UTF-8",
    "PYTHONPATH": "/app/src",
    "PYTHONDONTWRITEBYTECODE": "1",
    "PYTHONUNBUFFERED": "1",
    "HOME": "/tmp",
    "NEXT_TELEMETRY_DISABLED": "1",
}
children = {}
phase = "configuration"
auth_url = "http://127.0.0.1:9900"
mail = "tester@payablefix.example"


def step(name):
    global phase
    phase = name
    print("staging", name, flush=True)


def opts(user, env):
    account = pwd.getpwnam(user)
    return {
        "user": account.pw_uid,
        "group": account.pw_gid,
        "extra_groups": (),
        "env": {**BASE, **env},
        "stdout": subprocess.DEVNULL,
        "stderr": subprocess.DEVNULL,
    }


def start(name, user, args, env, cwd="/app"):
    children[name] = subprocess.Popen(args, cwd=cwd, **opts(user, env))


def check_children():
    for name, p in children.items():
        if p.poll() is not None:
            raise RuntimeError("exited " + name)


def wait_ok(url, marker=None):
    with httpx.Client(trust_env=False, timeout=4) as client:
        for _ in range(150):
            check_children()
            try:
                r = client.get(url)
                if r.status_code == 200 and (marker is None or marker in r.text):
                    return
            except httpx.HTTPError:
                pass
            time.sleep(0.4)
    raise TimeoutError()


def seed(uid, app_url, admin_url, signing):
    # Each process gets only its own connection and configuration.
    api = {
        **BASE,
        "APP_ENV": "staging",
        "DATABASE_URL": app_url,
        "AUTH_PROVIDER": "supabase",
        "SUPABASE_URL": auth_url,
        "SUPABASE_JWT_SECRET": signing,
        "STORAGE_BACKEND": "local",
        "STORAGE_DIR": "/app/storage",
        "LLM_PROVIDER": "none",
        "ERP_ADAPTER": "mock",
        "FINANCIAL_ACTION_HOLD": "true",
        "RESEARCH_ENABLED": "false",
        "OCR_ENGINE": "text_layer",
    }
    os.environ.update(api)
    from ap_invoice.config import settings
    from ap_invoice.db import set_rls_context
    from ap_invoice.services import audit_log
    from ap_invoice.services.trial_seed import seed_trial_tenant
    from psycopg.rows import dict_row

    assert settings.financial_actions_held and settings.auth_provider == "supabase"
    with psycopg.connect(admin_url, row_factory=dict_row) as conn:
        tenant = conn.execute(
            "INSERT INTO public.tenants(name, is_synthetic, is_trial, trial_expires_at)"
            " VALUES ('PayableFix staging - samples only', true, true, now() + interval '7 days') RETURNING id"
        ).fetchone()["id"]
        conn.execute(
            "INSERT INTO public.tenant_settings(tenant_id) VALUES(%s)", (tenant,)
        )
        conn.execute(
            "INSERT INTO public.memberships(user_id,tenant_id,role,approval_limit)"
            " VALUES (%s,%s,'ap_clerk',0)",
            (uid, tenant),
        )
        conn.execute("SET LOCAL ROLE ap_invoice_app")
        set_rls_context(conn, uid)
        samples = seed_trial_tenant(conn, tenant, uid)
        assert len(samples) == 5
        audit_log.write_audit(
            conn,
            tenant,
            uid,
            "trial_created",
            "tenant",
            tenant,
            {"role": "ap_clerk", "source": "synthetic"},
        )
        assert audit_log.verify_chain(conn, tenant)["intact"]
    with psycopg.connect(app_url) as app:
        assert app.execute(
            "SELECT current_user, rolsuper, rolbypassrls FROM pg_roles WHERE rolname=current_user"
        ).fetchone() == ("ap_invoice_app", False, False)
        assert (
            app.execute(
                "SELECT count(*) FROM invoices WHERE tenant_id=%s", (tenant,)
            ).fetchone()[0]
            == 0
        )
        set_rls_context(app, uid)
        assert (
            app.execute(
                "SELECT count(*) FROM invoices WHERE tenant_id=%s", (tenant,)
            ).fetchone()[0]
            == 5
        )
    return api


def main():
    password = os.environ.pop("PF_STAGE_PASSWORD", "")
    port = int(os.environ.get("PORT", "10000"))
    if port != 10000 or not re.fullmatch(r"[A-Za-z0-9_-]{32,90}", password):
        raise ValueError("missing test access")
    os.environ.clear()
    os.environ.update(BASE)
    admin_pw, auth_pw, app_pw, signing = [secrets.token_hex(32) for _ in range(4)]
    admin_url = f"postgresql://postgres:{admin_pw}@127.0.0.1:5432/postgres"
    auth_db = f"postgresql://supabase_auth_admin:{auth_pw}@127.0.0.1:5432/postgres"
    app_url = f"postgresql://ap_invoice_app:{app_pw}@127.0.0.1:5432/postgres"
    step("local database")
    root = Path(tempfile.mkdtemp(prefix="stage-db-"))
    pg = pwd.getpwnam("postgres")
    os.chown(root, pg.pw_uid, pg.pw_gid)
    data = str(root / "data")
    pwfile = root / "once"
    pwfile.write_text(admin_pw + "\n")
    pwfile.chmod(0o600)
    os.chown(pwfile, pg.pw_uid, pg.pw_gid)
    subprocess.run(
        [
            "initdb",
            "-D",
            data,
            "--username=postgres",
            "--auth=scram-sha-256",
            "--pwfile=" + str(pwfile),
            "--locale=C.UTF-8",
            "--encoding=UTF8",
            "--no-sync",
        ],
        check=True,
        **opts("postgres", {}),
    )
    pwfile.unlink()
    start(
        "postgres",
        "postgres",
        [
            "postgres",
            "-D",
            data,
            "-h",
            "127.0.0.1",
            "-k",
            str(root),
            "-c",
            "max_connections=25",
            "-c",
            "shared_buffers=12MB",
            "-c",
            "work_mem=1MB",
            "-c",
            "jit=off",
            "-c",
            "max_parallel_workers_per_gather=0",
        ],
        {},
    )
    for _ in range(100):
        check_children()
        try:
            conn = psycopg.connect(admin_url, connect_timeout=2)
            break
        except psycopg.OperationalError:
            time.sleep(0.25)
    else:
        raise TimeoutError()
    step("auth schema")
    with conn:
        conn.execute("CREATE EXTENSION pgcrypto")
        conn.execute(
            sql.SQL(
                "CREATE ROLE supabase_auth_admin LOGIN NOINHERIT PASSWORD {}"
            ).format(sql.Literal(auth_pw))
        )
        conn.execute("CREATE SCHEMA auth AUTHORIZATION supabase_auth_admin")
        conn.execute("ALTER ROLE supabase_auth_admin SET search_path TO auth,public")

    step("Supabase Auth")
    start(
        "auth",
        "authworker",
        ["/usr/local/bin/auth"],
        {
            "API_EXTERNAL_URL": auth_url + "/auth/v1",
            "GOTRUE_API_HOST": "127.0.0.1",
            "GOTRUE_API_PORT": "9999",
            "GOTRUE_SITE_URL": "http://127.0.0.1:3000",
            "GOTRUE_DB_DRIVER": "postgres",
            "GOTRUE_DB_DATABASE_URL": auth_db + "?sslmode=disable",
            "GOTRUE_DB_NAMESPACE": "auth",
            "GOTRUE_DB_MIGRATIONS_PATH": "/usr/local/etc/auth/migrations",
            "GOTRUE_DB_MAX_POOL_SIZE": "5",
            "GOTRUE_DB_MAX_IDLE_POOL_SIZE": "2",
            "GOTRUE_JWT_AUD": "authenticated",
            "GOTRUE_JWT_DEFAULT_GROUP_NAME": "authenticated",
            "GOTRUE_JWT_ADMIN_ROLES": "service_role",
            "GOTRUE_JWT_ISSUER": auth_url + "/auth/v1",
            "GOTRUE_JWT_SECRET": signing,
            "GOTRUE_JWT_EXP": "3600",
            "GOTRUE_DISABLE_SIGNUP": "true",
            "GOTRUE_EXTERNAL_EMAIL_ENABLED": "true",
            "GOTRUE_MAILER_AUTOCONFIRM": "true",
            "GOMAXPROCS": "1",
            "GOMEMLIMIT": "64MiB",
        },
    )
    wait_ok("http://127.0.0.1:9999/health")
    step("synthetic account")
    admin = jwt.encode(
        {
            "role": "service_role",
            "aud": "authenticated",
            "iss": auth_url + "/auth/v1",
            "exp": int(time.time()) + 60,
        },
        signing,
        algorithm="HS256",
    )
    r = httpx.post(
        "http://127.0.0.1:9999/admin/users",
        headers={"Authorization": "Bearer " + admin},
        json={"email": mail, "password": password, "email_confirm": True},
        timeout=20,
        trust_env=False,
    )
    r.raise_for_status()
    uid = UUID(r.json()["id"])
    del admin, password, r
    migrations = runpy.run_path("scripts/migrate-ci.py")["MIGRATIONS"]
    assert migrations[0].endswith("_auth_stub.sql") and len(migrations) == 22
    with psycopg.connect(admin_url, autocommit=True) as conn:
        if conn.execute("SELECT to_regprocedure('auth.uid()')").fetchone()[0] is None:
            conn.execute("""CREATE FUNCTION auth.uid() RETURNS uuid LANGUAGE sql STABLE AS $$
            SELECT (NULLIF(current_setting('request.jwt.claims', true),'')::jsonb ->> 'sub')::uuid $$""")
        conn.execute(
            "CREATE TABLE public.schema_migrations(filename text PRIMARY KEY,applied_at timestamptz NOT NULL DEFAULT now())"
        )
        for filename in migrations[1:]:
            step(filename)
            conn.execute((Path("supabase/migrations") / filename).read_text())
            conn.execute(
                "INSERT INTO public.schema_migrations(filename) VALUES(%s)", (filename,)
            )
    step("restricted app role")
    subprocess.run(
        [
            "psql",
            "-X",
            "-h",
            "127.0.0.1",
            "-U",
            "postgres",
            "-d",
            "postgres",
            "-v",
            "ON_ERROR_STOP=1",
        ],
        input=b"\\getenv app_password PF_ROLE_PASSWORD\n\\i scripts/db-create-app-role.sql\n",
        check=True,
        **opts("postgres", {"PGPASSWORD": admin_pw, "PF_ROLE_PASSWORD": app_pw}),
    )
    step("trial, RLS and audit")
    api = seed(uid, app_url, admin_url, signing)
    step("invoice API")
    start(
        "api",
        "apiworker",
        [
            "/app/.venv/bin/uvicorn",
            "ap_invoice.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            "8000",
            "--no-access-log",
        ],
        api,
    )
    wait_ok("http://127.0.0.1:8000/health", '"db":"up"')
    step("frontend")
    start(
        "web",
        "webworker",
        ["node", "server.js"],
        {
            "PORT": "3000",
            "HOSTNAME": "127.0.0.1",
            "NODE_ENV": "production",
            "API_BASE_URL": "http://127.0.0.1:8000",
            "NEXT_PUBLIC_SUPABASE_URL": auth_url,
            "NEXT_PUBLIC_SUPABASE_ANON_KEY": "staging-public-client",
            "NODE_OPTIONS": "--max-old-space-size=155",
        },
        cwd="/web",
    )
    wait_ok("http://127.0.0.1:3000/login", "Synthetic testing only")
    step("gateway")
    conf = Path("/tmp/staging-nginx.conf")
    conf.write_text(
        Path("staging/nginx.conf").read_text().replace("STAGE_PORT", str(port))
    )
    start("gateway", "www-data", ["nginx", "-c", str(conf), "-g", "daemon off;"], {})
    wait_ok(auth_url + "/auth/v1/health")
    step("ready")
    while True:
        check_children()
        time.sleep(1)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    try:
        main()
    except Exception as e:  # noqa: BLE001 - never log credentials or payloads during failure
        print(
            "Staging failed at",
            phase,
            type(e).__name__,
            getattr(e, "sqlstate", None),
            "line",
            __import__("traceback").extract_tb(e.__traceback__)[-1].lineno,
            flush=True,
        )
        for name, proc in children.items():
            if proc.poll() is not None:
                print(name, "exited", proc.returncode, flush=True)
        sys.exit(1)
    finally:
        for child in reversed(list(children.values())):
            child.terminate()
