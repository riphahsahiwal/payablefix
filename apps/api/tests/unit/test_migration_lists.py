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
(DATABASE.md §6): it deliberately checks only the first 10
migrations because the hosted DB does not have the ``20261125*``
migrations yet — but its own drift guard compared the 10-entry list
for EQUALITY with ``db-migrate.sh``'s 14-entry list, so the guard
itself could never pass. The guard is now a PREFIX check (the list
must equal the first N entries of ``db-migrate.sh``); this test pins
that property.

``scripts/db-init.sh`` carries no list of its own: it delegates to
``db-migrate.sh`` (``PGPORT="$PORT" bash scripts/db-migrate.sh``),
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
]


def _shell_list(path: Path) -> list[str]:
    """Parse a ``MIGRATIONS=( ... )`` block from a bash script."""
    text = path.read_text(encoding="utf-8")
    match = re.search(r"MIGRATIONS=\(\n(.*?)\)", text, re.DOTALL)
    assert match is not None, f"no MIGRATIONS block in {path}"
    return FILENAME_RE.findall(match.group(1))


def _python_tuple(path: Path) -> list[str]:
    """Parse the ``MIGRATIONS = ( ... )`` tuple from a Python file."""
    text = path.read_text(encoding="utf-8")
    match = re.search(r"MIGRATIONS = \(\n(.*?)\)", text, re.DOTALL)
    assert match is not None, f"no MIGRATIONS tuple in {path}"
    return FILENAME_RE.findall(match.group(1))


def test_disk_matches_canonical_order():
    """The 14 files on disk are exactly the canonical list, in order."""
    on_disk = sorted(p.name for p in MIGRATIONS_DIR.glob("*.sql"))
    assert sorted(EXPECTED_ORDER) == on_disk, (
        "supabase/migrations/ drifted from EXPECTED_ORDER: "
        f"missing={sorted(set(EXPECTED_ORDER) - set(on_disk))} "
        f"extra={sorted(set(on_disk) - set(EXPECTED_ORDER))}"
    )
    assert len(EXPECTED_ORDER) == len(set(EXPECTED_ORDER)), "duplicate in EXPECTED_ORDER"


def test_db_migrate_list_matches_disk():
    """db-migrate.sh (source of truth) lists all 14, in apply order."""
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
    """migrate-ci.py lists all 14, in apply order.

    Regression: it listed only 13 — missing the Gate 4 corrective
    migration 20261125120002 — so the CI smoke DB never applied it.
    """
    assert _python_tuple(REPO_ROOT / "scripts" / "migrate-ci.py") == EXPECTED_ORDER


def test_db_init_has_no_own_list():
    """db-init.sh must delegate to db-migrate.sh, not carry its own list."""
    text = (REPO_ROOT / "scripts" / "db-init.sh").read_text(encoding="utf-8")
    assert "bash scripts/db-migrate.sh" in text
    assert not FILENAME_RE.findall(text), "db-init.sh carries a hardcoded migration list"


def test_validate_hosted_list_is_a_prefix():
    """validate-hosted-supabase.sh checks the first 10 only (documented
    hosted exception, DATABASE.md §6) — and its drift guard must be a
    prefix check, not an equality check against db-migrate.sh."""
    listed = _shell_list(REPO_ROOT / "scripts" / "validate-hosted-supabase.sh")
    assert listed == EXPECTED_ORDER[:10], (
        f"validate-hosted list is not the first-10 prefix: {listed}"
    )
    text = (REPO_ROOT / "scripts" / "validate-hosted-supabase.sh").read_text(encoding="utf-8")
    assert "head -n" in text and "PREFIX" in text, (
        "validate-hosted drift guard must compare as a prefix (see DATABASE.md §6)"
    )
