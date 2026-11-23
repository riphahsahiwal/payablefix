"""Gate C — monitoring workflow schema-version assertion (TDD).

The monitoring workflow (``.github/workflows/monitoring.yml``) runs an
inline Python snippet against the hosted ``/health`` body. Since B-04,
``/health`` reports the exact applied migration filename instead of the
old ``v1+v2-applied`` heuristic, so the workflow's bare equality check
rejects a healthy post-deploy backend.

These tests execute the REAL snippet from the workflow file (extracted
verbatim, only the health-file path substituted) against synthetic
``/health`` bodies, so a passing suite proves the shipped workflow —
not a mirror of it — accepts exactly the two known transitional schema
states and rejects everything else.

Accepted (transitional, exact values only):
- ``v1+v2-applied`` — pre-deploy production state.
- ``20261123120002_auth_user_by_id_revoke_anon.sql`` — post-deploy state
  (the FR-40 migration; the newest migration on this tree).

Rejected: missing / unknown / malformed ``schema_version``, a non-``ok``
``status``, and a down database. In particular the superseded post-deploy
values ``20261123120000_decider_membership_lookup.sql`` (Gate C) and
``20261123120001_membership_lookup_revoke_anon.sql`` (Gate B) are now
REJECTED: a live /health reporting either is missing a later security
migration (Gate G correction, verified live against the built image's
/health — see docs/project/FINAL_TEST_VERIFICATION.md §G-01; FR-40
extends the same rule one migration further, GAPS2).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import textwrap
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[4]
WORKFLOW = REPO_ROOT / ".github" / "workflows" / "monitoring.yml"

OLD_SCHEMA_VERSION = "v1+v2-applied"
NEW_SCHEMA_VERSION = "20261123120002_auth_user_by_id_revoke_anon.sql"
# Superseded Gate C post-deploy value: a /health reporting this is
# missing the Gate B migration and must FAIL the probe (Gate G).
SUPERSEDED_SCHEMA_VERSION = "20261123120000_decider_membership_lookup.sql"
# Superseded Gate B post-deploy value: a /health reporting this is
# missing the FR-40 migration and must FAIL the probe (GAPS2 — the
# FR-40 hotfix added migration 20261123120002 without updating the
# workflow allowlist, the same defect class Gate G caught as G-01).
SUPERSEDED_GATEB_SCHEMA_VERSION = "20261123120001_membership_lookup_revoke_anon.sql"


def _extract_health_snippet() -> str:
    """Return the workflow's inline ``python3 -c`` health-check snippet."""
    text = WORKFLOW.read_text(encoding="utf-8")
    match = re.search(r'python3 -c "\n(.*?)\n\s*"$', text, re.DOTALL | re.MULTILINE)
    assert match is not None, "health-check python snippet not found in monitoring.yml"
    # The snippet carries the workflow step's YAML indentation; strip
    # it so the code runs exactly as the shell would pass it to python.
    return textwrap.dedent(match.group(1))


def _run_snippet(payload: dict) -> subprocess.CompletedProcess[str]:
    """Run the real workflow snippet against a synthetic /health body.

    Returns the completed process; exit code 0 means the probe accepts
    the body, non-zero means it rejects it.
    """
    snippet = _extract_health_snippet()
    # The snippet reads a fixed path; point it at a scratch file under
    # the test's own tmp dir instead of the live /tmp/health.json.
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        health_file = Path(tmp) / "health.json"
        health_file.write_text(json.dumps(payload), encoding="utf-8")
        patched = snippet.replace("/tmp/health.json", str(health_file))
        return subprocess.run(
            [sys.executable, "-c", patched],
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )


def _ok_body(**overrides: object) -> dict:
    body: dict = {
        "status": "ok",
        "service": "ap-invoice-api",
        "llm_provider": "none",
        "erp_adapter": "mock",
        "db": "up",
        "schema_version": NEW_SCHEMA_VERSION,
    }
    body.update(overrides)
    return body


def test_workflow_yaml_parses_and_has_expected_schedule():
    """Guard: the workflow file stays valid YAML with its schedule intact."""
    data = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    # PyYAML (YAML 1.1) reads the `on:` key as boolean True.
    triggers = data.get("on", data.get(True))
    assert triggers["schedule"] == [{"cron": "17 */6 * * *"}]
    assert data["jobs"]["probe"]["runs-on"] == "ubuntu-latest"


def test_old_schema_version_accepted_during_transition():
    """(a) Pre-deploy production state must pass the probe."""
    result = _run_snippet(_ok_body(schema_version=OLD_SCHEMA_VERSION))
    assert result.returncode == 0, result.stderr


def test_new_schema_version_accepted_after_deploy():
    """(b) Post-deploy state (FR-40 migration filename) must pass."""
    result = _run_snippet(_ok_body(schema_version=NEW_SCHEMA_VERSION))
    assert result.returncode == 0, result.stderr


def test_superseded_schema_version_rejected():
    """(b2) The Gate C post-deploy value must now fail: a DB reporting
    it is missing the Gate B security migration (Gate G)."""
    result = _run_snippet(_ok_body(schema_version=SUPERSEDED_SCHEMA_VERSION))
    assert result.returncode != 0


def test_superseded_gateb_schema_version_rejected():
    """(b3) The Gate B post-deploy value must now fail: a DB reporting
    it is missing the FR-40 security migration (GAPS2)."""
    result = _run_snippet(_ok_body(schema_version=SUPERSEDED_GATEB_SCHEMA_VERSION))
    assert result.returncode != 0


def test_missing_schema_version_rejected():
    """(c) A /health body without schema_version must fail the probe."""
    body = _ok_body()
    del body["schema_version"]
    result = _run_snippet(body)
    assert result.returncode != 0


def test_unknown_schema_version_rejected():
    """(d) Any schema value other than the two known states must fail."""
    for bad in (
        SUPERSEDED_SCHEMA_VERSION,  # Gate C value: missing Gate B migration
        SUPERSEDED_GATEB_SCHEMA_VERSION,  # Gate B value: missing FR-40 migration
        "20261199999999_some_future_migration.sql",
        "20261115130001_fix_auth_uid_empty_claims.sql",  # older filename
        "v1-applied",
        "v1-not-applied",
        "",
        "v1+v2-applied ",  # trailing whitespace: not the exact value
    ):
        result = _run_snippet(_ok_body(schema_version=bad))
        assert result.returncode != 0, f"unexpectedly accepted: {bad!r}"


def test_health_status_failure_rejected():
    """(e) A non-ok status must fail the probe even with a good schema."""
    result = _run_snippet(_ok_body(status="degraded"))
    assert result.returncode != 0


def test_database_down_state_rejected():
    """(f) The db-down body /health really returns must fail the probe."""
    result = _run_snippet(_ok_body(status="degraded", db="down", schema_version="v1-not-applied"))
    assert result.returncode != 0
