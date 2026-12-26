"""Stream B (master mission) — migration-list drift guard (TDD).

DATABASE.md §6 requires every new migration to be added to all four
hardcoded lists: ``apps/api/tests/integration/conftest.py``
(``_apply_migrations`` + the ``schema_migrations`` tracking insert),
``scripts/db-migrate.sh``, ``scripts/migrate-ci.py`` and
``scripts/validate-hosted-supabase.sh``. The lists drift silently:
a migration missing from conftest leaves the test DB without the new
column (2026-11-15: ``explanation_source`` missing → 15 integration
failures); a migration missing from ``migrate-ci.py`` leaves the CI
smoke DB without it.

Drift found 2026-11-28 (Stream B reconciliation, 14 files on disk):
``scripts/migrate-ci.py`` still lists only 13 migrations — it is
missing ``20261125120002_set_approval_limit_revoke_anon.sql``, the
Gate 4 corrective migration that revokes the anon/authenticated
grants on ``set_approval_limit`` / ``revoked_tokens``. A CI smoke DB
built from that list would keep the pre-revocation grants, so the
revocation the Gate 4 tests assert would never be exercised there.

``validate-hosted-supabase.sh`` is the documented exception
(DATABASE.md §6): it lists only the migrations the hosted DB is
expected to have — the full list minus ``NOT_HOSTED`` (the local-only
auth stub, which must never be applied hosted, and
``20261125120003`` until its founder approval lands). Its drift guard
asserts exactly that property (validator list == db-migrate.sh list
minus NOT_HOSTED); this test pins it. A new migration that lands in
db-migrate.sh without a hosted decision fails the guard — by design.

Reconciled 2026-11-28 (Stream H, integration): the earlier PREFIX
guard (Stream B) carried a stale premise — the hosted DB DOES hold
the ``20261125*`` migrations (ledger 13) — and the 10-entry list left
the validator blind to them. The 13-entry list + NOT_HOSTED rule
replaces it; the prefix test below was replaced with the
minus-NOT_HOSTED test.

``scripts/db-init.sh`` carries no list of its own: it delegates to
``scripts/db-migrate.sh`` (``PGPORT="$PORT" bash scripts/db-migrate.sh``),
so it cannot drift — this test pins that delegation too.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
MIGRATIONS_DIR = REPO_ROOT / "supabase" / "migrations"
FILENAME_RE = re.compile(r"\d{14}_[a-z0-9_]+\.sql")

# The canonical apply order is the db-migrate.sh order, NOT
# alphabetical: the auth stub must run BEFORE v1 (v1 references
# auth.users), and alphabetical order would put v1 first.
EXPECTED_ORDER = [
    "20261114130000_auth_stub.sql",
    "20261114120000_v1_core_schema.sql",
    "20261114130001_tenant_settings.sql",
    "20261114130002_fix_memberships_rls.sql",
    "20261114130003_explanation_source.sql",
    "20261115130000_force_rls_app_role.sql",
    "20261115130001_fix_auth_uid_empty_claims.sql",
    "20261123120000_decider_membership_lookup.sql",
    "20261123120001_membership_lookup_revoke_anon.sql",
    "20261123120002_auth_user_by_id_revoke_anon.sql",
    "20261125120000_p5_financial_policy.sql",
    "20261125120000_session_revocation.sql",
    "20261125120001_membership_limit_admin.sql",
    "20261125120002_set_approval_limit_revoke_anon.sql",
    "20261125120003_auth_user_credential_revoke_anon.sql",
    "20261129120001_evaluation_trials.sql",
    "20261129120002_evaluation_two_seats_supabase.sql",
    "20261129120003_evaluation_trial_seat_ambiguity_fix.sql",
    "20261129120004_evaluation_trial_seat_ambiguity_fix2.sql",
    "20261130120000_evaluation_operator_role.sql",
    "20261218120000_serialize_trial_seats.sql",
    "20261218130000_trial_permissions.sql",
]

# Migrations db-migrate.sh applies that the hosted pilot must never
# be expected to have (see validate-hosted-supabase.sh NOT_HOSTED):
# the local-only auth stub, and the A-01 corrective migration until
# its founder approval lands and it is applied hosted, and the
# Task 7 evaluation-trials migration until its founder approval lands
# (evaluation redemption is stub-mode only; never apply hosted
# without the founder's decision), and the Task 14 completion
# migration alongside it (same hosted status; D-1 closed by founder
# approval of the evaluation as proposed, D-2 still a separate
# decision), and the Task 14 42702 fix migrations alongside those.
EXPECTED_NOT_HOSTED = [
    "20261114130000_auth_stub.sql",
    "20261125120003_auth_user_credential_revoke_anon.sql",
    "20261129120001_evaluation_trials.sql",
    "20261129120002_evaluation_two_seats_supabase.sql",
    "20261129120003_evaluation_trial_seat_ambiguity_fix.sql",
    "20261129120004_evaluation_trial_seat_ambiguity_fix2.sql",
    "20261130120000_evaluation_operator_role.sql",
    "20261218120000_serialize_trial_seats.sql",
    "20261218130000_trial_permissions.sql",
]


def _shell_list(path: Path, block: str = "MIGRATIONS") -> list[str]:
    """Parse a ``<block>=( ... )`` block from a bash script."""
    text = path.read_text(encoding="utf-8")
    match = re.search(rf"{block}=\(\n(.*?)\)", text, re.DOTALL)
    assert match is not None, f"no {block} block in {path}"
    return FILENAME_RE.findall(match.group(1))


def _python_tuple(path: Path) -> list[str]:
    """Parse the ``MIGRATIONS = ( ... )`` tuple from a Python file."""
    text = path.read_text(encoding="utf-8")
    match = re.search(r"MIGRATIONS = \(\n(.*?)\)", text, re.DOTALL)
    assert match is not None, f"no MIGRATIONS tuple in {path}"
    return FILENAME_RE.findall(match.group(1))


def test_disk_matches_canonical_order():
    """The files on disk match the canonical list."""
    on_disk = sorted(p.name for p in MIGRATIONS_DIR.glob("*.sql"))
    assert sorted(EXPECTED_ORDER) == on_disk, (
        "supabase/migrations/ drifted from EXPECTED_ORDER: "
        f"missing={sorted(set(EXPECTED_ORDER) - set(on_disk))} "
        f"extra={sorted(set(on_disk) - set(EXPECTED_ORDER))}"
    )
    assert len(EXPECTED_ORDER) == len(set(EXPECTED_ORDER)), "duplicate in EXPECTED_ORDER"


def test_db_migrate_list_matches_disk():
    """db-migrate.sh lists every migration in apply order."""
    assert _shell_list(REPO_ROOT / "scripts" / "db-migrate.sh") == EXPECTED_ORDER


def test_conftest_lists_match_db_migrate():
    """Both conftest tuples (apply + tracking insert) match db-migrate.sh."""
    text = (REPO_ROOT / "apps" / "api" / "tests" / "integration" / "conftest.py").read_text(
        encoding="utf-8"
    )
    found = FILENAME_RE.findall(text)
    assert len(found) == 2 * len(EXPECTED_ORDER), (
        f"conftest.py holds {len(found)} migration filenames, expected {2 * len(EXPECTED_ORDER)}"
    )
    assert found[: len(EXPECTED_ORDER)] == EXPECTED_ORDER, "conftest _apply_migrations drifted"
    assert found[len(EXPECTED_ORDER) :] == EXPECTED_ORDER, "conftest tracking-insert drifted"


def test_migrate_ci_list_matches_db_migrate():
    """migrate-ci.py lists every migration in apply order.

    Regression: it listed only 13 — missing the Gate 4 corrective
    migration 20261125120002 — so the CI smoke DB never applied it.
    """
    assert _python_tuple(REPO_ROOT / "scripts" / "migrate-ci.py") == EXPECTED_ORDER


def test_db_init_has_no_own_list():
    """db-init.sh must delegate to db-migrate.sh, not carry its own list."""
    text = (REPO_ROOT / "scripts" / "db-init.sh").read_text(encoding="utf-8")
    assert "bash scripts/db-migrate.sh" in text
    assert not FILENAME_RE.findall(text), "db-init.sh carries a hardcoded migration list"


def test_validate_hosted_list_matches_db_migrate_minus_not_hosted():
    """validate-hosted-supabase.sh lists exactly the hosted-applied
    migrations: db-migrate.sh minus NOT_HOSTED (documented hosted
    exception, DATABASE.md §6). Its drift guard must encode the same
    rule — a new migration without a hosted decision fails it."""
    script = REPO_ROOT / "scripts" / "validate-hosted-supabase.sh"
    listed = _shell_list(script)
    not_hosted = _shell_list(script, block="NOT_HOSTED")
    assert not_hosted == EXPECTED_NOT_HOSTED, (
        f"validate-hosted NOT_HOSTED changed without a decision: {not_hosted}"
    )
    expected = [m for m in EXPECTED_ORDER if m not in EXPECTED_NOT_HOSTED]
    assert listed == expected, (
        f"validate-hosted list is not db-migrate.sh minus NOT_HOSTED: {listed}"
    )
    text = script.read_text(encoding="utf-8")
    assert "NOT_HOSTED" in text and "minus NOT_HOSTED" in text, (
        "validate-hosted drift guard must filter NOT_HOSTED (see DATABASE.md §6)"
    )
