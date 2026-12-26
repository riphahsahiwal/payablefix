"""Gate C / N-15 / B-05 — monitoring workflow schema-version assertion (TDD).

The monitoring workflow (``.github/workflows/monitoring.yml``) runs an
inline Python snippet against the hosted ``/health`` body. Since B-04,
``/health`` reports the exact applied migration filename instead of the
old ``v1+v2-applied`` heuristic — specifically ``max(filename)`` from
``public.schema_migrations`` (see ``apps/api/src/ap_invoice/main.py``).

N-15 (2026-11-25, Phase 4b): the allowlist was narrowed to the single
deployed filename and the snippet runs via a quoted heredoc
(``python3 - <<'PY'``).

Why the heredoc: the previous ``python3 -c "..."`` form stripped the
inner double quotes at the shell level, so the first scheduled run on
``f6487d4`` (run 45501320105, 2026-11-24 18:17 slot) failed with
``SyntaxError: invalid decimal literal`` at the filename line while the
backend was healthy. These tests execute the REAL snippet from the
workflow file, and ``test_workflow_step_survives_shell`` additionally
executes the shipped step through ``bash`` itself — the old
``python3 -c`` form fails that test, which is the point: the earlier
tests invoked the snippet via subprocess argv and bypassed the shell
entirely, which is exactly how the defect shipped with 9/9 green.

B-05 fix (2026-11-28): the N-15 exact-filename assertion went stale
twice — Gate 2 migration ``20261125120001_membership_limit_admin.sql``
and Gate 4 migration ``20261125120002_set_approval_limit_revoke_anon.sql``
— and failed every scheduled run deterministically on a healthy backend
(runs 45707001301, 45782782836, 45899269013, 45967284481; B-05 interim
verdict FAIL, 10/20 slots covered, zero successful probes since
2026-11-24 09:57 UTC). The assertion is now a FLOOR, not an exact
filename: the reported value must match the migration-filename pattern
and be lexicographically at or past the floor. This is monotone-safe
because ``/health`` reports ``max(filename)`` and that max never moves
backward as migrations are added — so a future migration passes
automatically, and the probe can never again fail a healthy post-deploy
backend for being too new. The probe's job is to catch a backend that
is BEHIND (missing the floor migration), not one that is ahead.

Accepted (at or past the floor):
- ``20261125120002_set_approval_limit_revoke_anon.sql`` — the floor
  (the live Gate 4 migration; the newest migration on this tree).
- Any later migration filename (e.g. a future ``20261128…`` file).

Rejected: the transitional ``v1+v2-applied`` value, the superseded
post-deploy values ``20261123120000_decider_membership_lookup.sql``
(Gate C), ``20261123120001_membership_lookup_revoke_anon.sql``
(Gate B) and ``20261123120002_auth_user_by_id_revoke_anon.sql``
(FR-40 — the value the old exact assertion pinned), any older
filename, missing / non-string / malformed ``schema_version``, a
non-``ok`` ``status``, and a down database.

Login-page assertion (2026-11-29 fix): the same staleness defect
class hit the login-page check — the workflow grepped for the
pre-design-system tagline, the design-system publish changed the
login copy, and run 46238408480 (06:17 UTC slot) failed on a healthy
site. The assertion is now ``grep -F`` on the visible copy
("Every mismatch, explained"), pinned by tests (h)–(h3) below, so a
future copy change fails the suite instead of the schedule.
"""

from __future__ import annotations

import json
import re
import shlex
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[4]
_BASH = "C:/Program Files/Git/bin/bash.exe" if sys.platform == "win32" else "bash"
WORKFLOW = REPO_ROOT / ".github" / "workflows" / "monitoring.yml"

# Floor (B-05 fix): the newest migration on this tree (Gate 4 corrective).
# The probe accepts this value and anything lexicographically later.
FLOOR_SCHEMA_VERSION = "20261125120002_set_approval_limit_revoke_anon.sql"
# A future migration filename: must pass — the probe must not fail a
# healthy post-deploy backend for being too new (the B-05 defect).
FUTURE_SCHEMA_VERSION = "20261128120000_some_future_migration.sql"
# Transitional pre-deploy value: no longer accepted since N-15 narrowed
# the allowlist to the deployed filename.
OLD_SCHEMA_VERSION = "v1+v2-applied"
# Superseded Gate C post-deploy value: a /health reporting this is
# missing the Gate B migration and must FAIL the probe (Gate G).
SUPERSEDED_SCHEMA_VERSION = "20261123120000_decider_membership_lookup.sql"
# Superseded Gate B post-deploy value: a /health reporting this is
# missing the FR-40 migration and must FAIL the probe (GAPS2 — the
# FR-40 hotfix added migration 20261123120002 without updating the
# workflow allowlist, the same defect class Gate G caught as G-01).
SUPERSEDED_GATEB_SCHEMA_VERSION = "20261123120001_membership_lookup_revoke_anon.sql"
# Superseded FR-40 post-deploy value: the value the N-15 exact
# assertion pinned. A /health reporting this is missing the Gate 2
# and Gate 4 migrations and must FAIL the probe (B-05).
SUPERSEDED_FR40_SCHEMA_VERSION = "20261123120002_auth_user_by_id_revoke_anon.sql"
# Login-page assertion (2026-11-29 fix): the visible login copy the
# probe asserts, as a fixed string. The old tagline assertion went
# stale when the design-system publish changed the login copy
# (run 46238408480, 06:17 UTC slot, healthy site).
LOGIN_PAGE_ASSERTION = "Every mismatch, explained"
# The stale pre-design-system tagline the old assertion grepped for.
# It occurs 0 times in the live login HTML since the publish.
STALE_LOGIN_TAGLINE = "AI reads and explains. Deterministic code decides. Humans approve."


def _extract_health_snippet() -> str:
    """Return the workflow's inline heredoc health-check snippet.

    The workflow runs ``python3 - <<'PY'``; the snippet is the heredoc
    body. The YAML indentation is stripped so the code runs exactly as
    the shell would pass it to python.
    """
    text = WORKFLOW.read_text(encoding="utf-8")
    match = re.search(r"python3 - <<'PY'\n(.*?)\n *PY", text, re.DOTALL)
    assert match is not None, "health-check heredoc snippet not found in monitoring.yml"
    return textwrap.dedent(match.group(1))


def _extract_shell_step() -> str:
    """Return the shipped python invocation exactly as the runner sees it.

    The workflow file's YAML literal block is dedented by the YAML
    parser before the shell sees it, so the raw lines are dedented
    here too — including the ``PY`` terminator, which must sit at
    column 0 for the heredoc to close. Run through ``bash -c`` this
    reproduces the runner's shell parsing, quotes included.
    """
    text = WORKFLOW.read_text(encoding="utf-8")
    match = re.search(r"(python3 - <<'PY'\n.*?\n *PY)", text, re.DOTALL)
    assert match is not None, "health-check heredoc block not found in monitoring.yml"
    block = match.group(1)
    # The invocation line itself carries no indent, so a plain
    # dedent of the whole block is a no-op (common prefix is empty).
    # Dedent the body lines only — that is what YAML does to the
    # literal block, and it puts the PY terminator at column 0.
    first, _, rest = block.partition("\n")
    return first + "\n" + textwrap.dedent(rest)


def _run_snippet(payload: dict) -> subprocess.CompletedProcess[str]:
    """Run the real workflow snippet against a synthetic /health body.

    Returns the completed process; exit code 0 means the probe accepts
    the body, non-zero means it rejects it.
    """
    snippet = _extract_health_snippet()
    # The snippet reads a fixed path; point it at a scratch file under
    # the test's own tmp dir instead of the live /tmp/health.json.
    with tempfile.TemporaryDirectory() as tmp:
        health_file = Path(tmp) / "health.json"
        health_file.write_text(json.dumps(payload), encoding="utf-8")
        patched = snippet.replace("'/tmp/health.json'", json.dumps(health_file.as_posix()))
        return subprocess.run(
            [sys.executable, "-c", patched],
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )


def _run_step_through_shell(payload: dict) -> subprocess.CompletedProcess[str]:
    """Run the shipped step through bash, exactly as the runner does.

    Same synthetic /health body as ``_run_snippet`` (path substituted),
    but the invocation goes through ``bash -c`` so shell quoting is
    exercised. A workflow that regresses to ``python3 -c "..."`` with
    inner double quotes fails here with the run-45501320105
    SyntaxError, even though the argv-level test above would pass.
    """
    step = _extract_shell_step()
    with tempfile.TemporaryDirectory() as tmp:
        health_file = Path(tmp) / "health.json"
        health_file.write_text(json.dumps(payload), encoding="utf-8")
        patched = step.replace("'/tmp/health.json'", json.dumps(health_file.as_posix()))
        if sys.platform == "win32":
            python = shlex.quote(Path(sys.executable).as_posix())
            patched = f'python3() {{ {python} "$@"; }}\n' + patched
        return subprocess.run(
            [_BASH, "-c", patched],
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )


def _extract_login_grep() -> str:
    """Return the shipped login-page grep line from the workflow file."""
    text = WORKFLOW.read_text(encoding="utf-8")
    match = re.search(r"(?m)^\s*grep .* /tmp/login\.html$", text)
    assert match is not None, "login-page grep line not found in monitoring.yml"
    return match.group(0).strip()


def _run_login_grep(html: str) -> subprocess.CompletedProcess[str]:
    """Run the shipped login-page grep against fixture HTML.

    The path /tmp/login.html is substituted with a scratch file, so
    the real shipped command runs exactly as the runner runs it.
    """
    step = _extract_login_grep()
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "login.html"
        page.write_text(html, encoding="utf-8")
        patched = step.replace("/tmp/login.html", shlex.quote(page.as_posix()))
        return subprocess.run(
            [_BASH, "-c", patched],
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
        "schema_version": FLOOR_SCHEMA_VERSION,
    }
    body.update(overrides)
    return body


def test_workflow_yaml_parses_and_has_expected_schedule():
    """Guard: the workflow file stays valid YAML with its schedule intact."""
    data = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    # PyYAML (YAML 1.1) reads the `on:` key as boolean True.
    triggers = data.get("on", data.get(True))
    assert triggers["schedule"] == [
        {"cron": "17 */6 * * *"},
        {"cron": "51 0,6,12,18 * * *"},
        {"cron": "39 1,7,13,19 * * *"},
    ]
    assert data["jobs"]["probe"]["runs-on"] == "ubuntu-latest"


def test_workflow_uses_heredoc_not_double_quoted_c():
    """Guard: the health step must not use `python3 -c "..."`.

    The double-quoted form strips inner double quotes at the shell
    level (run 45501320105). The heredoc is the fix; if the form
    changes again, this fails loudly instead of the schedule failing.
    (Line-anchored: the workflow's own comment mentions the old form
    by name — only an actual invocation line counts.)
    """
    text = WORKFLOW.read_text(encoding="utf-8")
    assert re.search(r"(?m)^\s*python3 -c \"", text) is None
    assert "python3 - <<'PY'" in text


def test_floor_schema_version_accepted():
    """(b) The live state (Gate 4 migration filename) must pass."""
    result = _run_snippet(_ok_body(schema_version=FLOOR_SCHEMA_VERSION))
    assert result.returncode == 0, result.stderr


def test_future_schema_version_accepted():
    """(b2) B-05 fix: a later migration filename must pass.

    The exact-filename assertion failed every scheduled run after the
    Gate 2 / Gate 4 migrations landed. The floor accepts anything at
    or past it, so the next migration cannot re-break the schedule.
    """
    result = _run_snippet(_ok_body(schema_version=FUTURE_SCHEMA_VERSION))
    assert result.returncode == 0, result.stderr


def test_old_schema_version_rejected_after_narrowing():
    """(a) N-15: the transitional pre-deploy value must now FAIL.

    The deploy is confirmed live; a backend still reporting
    ``v1+v2-applied`` is not on the deployed code.
    """
    result = _run_snippet(_ok_body(schema_version=OLD_SCHEMA_VERSION))
    assert result.returncode != 0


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


def test_superseded_fr40_schema_version_rejected():
    """(b4) B-05: the FR-40 value the old exact assertion pinned must
    now fail — a DB reporting it is missing the Gate 2 and Gate 4
    migrations (below the floor)."""
    result = _run_snippet(_ok_body(schema_version=SUPERSEDED_FR40_SCHEMA_VERSION))
    assert result.returncode != 0


def test_missing_schema_version_rejected():
    """(c) A /health body without schema_version must fail the probe."""
    body = _ok_body()
    del body["schema_version"]
    result = _run_snippet(body)
    assert result.returncode != 0


def test_unknown_schema_version_rejected():
    """(d) Any schema value below the floor, or malformed, must fail."""
    for bad in (
        OLD_SCHEMA_VERSION,  # pre-deploy value: no longer accepted (N-15)
        SUPERSEDED_SCHEMA_VERSION,  # Gate C value: missing Gate B migration
        SUPERSEDED_GATEB_SCHEMA_VERSION,  # Gate B value: missing FR-40 migration
        SUPERSEDED_FR40_SCHEMA_VERSION,  # FR-40 value: below the floor (B-05)
        "20261115130001_fix_auth_uid_empty_claims.sql",  # older filename
        "20261125120001_membership_limit_admin.sql",  # Gate 2 value: below the floor
        "v1-applied",
        "v1-not-applied",
        "",
        "20261125120002_set_approval_limit_revoke_anon.sql ",  # trailing whitespace: not the exact value
        "not-a-migration",
        123,  # non-string schema_version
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


def test_workflow_step_survives_shell():
    """(g) Shell fidelity (run 45501320105 regression): the shipped step,
    executed through bash exactly as the runner executes it, accepts
    the healthy deployed body and rejects the superseded Gate B body.

    The argv-level tests above cannot catch a quoting regression —
    they bypass the shell. This one runs the real invocation through
    ``bash -c``, so a ``python3 -c "..."`` regression fails here with
    the same SyntaxError the schedule hit.
    """
    good = _run_step_through_shell(_ok_body())
    assert good.returncode == 0, good.stderr
    assert "health OK" in good.stdout
    bad = _run_step_through_shell(_ok_body(schema_version=SUPERSEDED_GATEB_SCHEMA_VERSION))
    assert bad.returncode != 0


def test_login_page_assertion_is_fixed_string_visible_copy():
    """(h) 2026-11-29 fix: the login assertion must be grep -F on the
    visible copy. The old regex grep for the pre-design-system tagline
    failed run 46238408480 on a healthy site after the publish changed
    the copy. A regex (or the old string) fails this test loudly
    instead of the schedule failing."""
    step = _extract_login_grep()
    assert step == f'grep -F -q "{LOGIN_PAGE_ASSERTION}" /tmp/login.html'
    assert STALE_LOGIN_TAGLINE not in step


def test_login_page_grep_accepts_live_copy():
    """(h2) The shipped grep passes against HTML carrying the live
    login copy (visible heading + metadata description)."""
    html = (
        '<html><head><meta name="description" content="PayableFix: '
        "AI reads and explains supplier invoices. Deterministic code "
        'decides. Humans approve."></head><body><h1>Every mismatch, '
        "explained</h1></body></html>"
    )
    result = _run_login_grep(html)
    assert result.returncode == 0, result.stderr


def test_login_page_grep_rejects_old_copy_only():
    """(h3) The shipped grep fails against HTML carrying only the old
    pre-design-system tagline — the exact page state that made run
    46238408480 fail. If the copy regresses, the probe fails loudly
    instead of silently passing on a stale string."""
    html = (
        "<html><body><p>AI reads and explains. Deterministic code "
        "decides. Humans approve.</p></body></html>"
    )
    result = _run_login_grep(html)
    assert result.returncode != 0
