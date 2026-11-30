"""Regression test for the 2026-11-30 hosted sign-in failure.

Root cause: ``repo.get_memberships`` (Task 7, commit 5279b29) selects
``t.is_trial`` / ``t.trial_expires_at`` — columns added by migration
001 (``20261129120001_evaluation_trials.sql``), which is NOT applied
on the hosted pilot (ledger 14 until the founder applies D-2). The
query raised ``UndefinedColumn`` (42703) on every authenticated call,
so the API's ``/auth/me`` 500d and the web login route answered 502
"Sign-in succeeded but the session could not be read." — while the
Supabase sign-in itself had succeeded. The fix: ``get_memberships``
falls back to the base columns when the trial columns are absent.

The test drops the two columns (superuser DDL, same DSN the session
conftest uses), then proves the approver AND the clerk can still log
in and read ``/me`` with the trial flags defaulted — and restores the
columns in ``finally`` so the rest of the suite is unaffected.
"""

import psycopg
import pytest

# Superuser DSN for the test database — same value as
# tests/integration/conftest.py TEST_DSN (local-test-only).
TEST_DSN = "postgresql://postgres:postgres@127.0.0.1:5432/ap_invoice_test"


def _drop_trial_columns() -> None:
    # trial_retention_until (migration 002) is a GENERATED column
    # computed from trial_expires_at, so it must go first.
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute("ALTER TABLE public.tenants DROP COLUMN IF EXISTS trial_retention_until")
        cur.execute(
            "ALTER TABLE public.tenants DROP CONSTRAINT IF EXISTS tenants_trial_requires_expiry"
        )
        cur.execute("ALTER TABLE public.tenants DROP COLUMN IF EXISTS is_trial")
        cur.execute("ALTER TABLE public.tenants DROP COLUMN IF EXISTS trial_expires_at")


def _restore_trial_columns() -> None:
    # Exactly the definitions migration 001 applies, so the schema
    # returns to the migrated state.
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "ALTER TABLE public.tenants "
            "ADD COLUMN IF NOT EXISTS is_trial boolean NOT NULL DEFAULT false"
        )
        cur.execute(
            "ALTER TABLE public.tenants ADD COLUMN IF NOT EXISTS trial_expires_at timestamptz"
        )
        cur.execute(
            "ALTER TABLE public.tenants "
            "ADD CONSTRAINT tenants_trial_requires_expiry "
            "CHECK (not is_trial or trial_expires_at is not null)"
        )
        cur.execute(
            "ALTER TABLE public.tenants "
            "ADD COLUMN IF NOT EXISTS trial_retention_until timestamptz "
            "GENERATED ALWAYS AS (((trial_expires_at AT TIME ZONE 'UTC'::text) "
            "+ '30 days'::interval) AT TIME ZONE 'UTC'::text) STORED"
        )


@pytest.mark.parametrize("email", ["approver@demo.test", "clerk@demo.test"])
def test_login_and_me_without_trial_columns(client, email):
    try:
        _drop_trial_columns()
        login = client.post(
            "/api/v1/auth/login",
            json={"email": email, "password": "demo1234"},
        )
        assert login.status_code == 200, login.text
        token = login.json()["access_token"]
        me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert me.status_code == 200, me.text
        memberships = me.json()["memberships"]
        assert memberships, "expected at least one membership"
        assert memberships[0]["is_trial"] is False
        assert memberships[0]["trial_expires_at"] is None
    finally:
        _restore_trial_columns()
