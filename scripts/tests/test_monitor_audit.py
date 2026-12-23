"""The temporary risk decision may follow only PR 19 and its immediate merge."""

import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import monitor_audit as audit

NOW = datetime(2026, 12, 23, tzinfo=UTC)
PR = {
    "GITHUB_EVENT_NAME": "pull_request",
    "GITHUB_REPOSITORY": "riphahsahiwal/payablefix",
    "GITHUB_REF": "refs/pull/19/merge",
    "GITHUB_HEAD_REF": "codex/monitoring-continuity",
    "GITHUB_BASE_REF": "main",
}
PUSH = {**PR, "GITHUB_EVENT_NAME": "push", "GITHUB_REF": "refs/heads/main"}


def allowed(env, now=NOW, *, base=None, parent=None, apps=None):
    return audit.permitted(
        env,
        now,
        [base or audit.BASE, "b" * 40],
        [parent or audit.REVIEWED],
        apps or audit.APPS,
    )


@pytest.mark.parametrize("env", [PR, PUSH])
def test_scope_and_expiry(env):
    assert allowed(env)
    assert not allowed(env, datetime(2026, 12, 25, tzinfo=UTC))
    assert not allowed(env, base="d" * 40)
    assert not allowed(env, apps="c" * 40)
    assert not allowed(env, parent="a" * 40)
    assert not allowed({**env, "GITHUB_REPOSITORY": "fork/payablefix"})
    for parents in ([], [audit.BASE], [audit.BASE, "x", "y"]):
        assert not audit.permitted(env, NOW, parents, [audit.REVIEWED], audit.APPS)


@pytest.mark.parametrize(
    "env",
    [
        {},
        {**PR, "GITHUB_REF": "refs/pull/20/merge"},
        {**PR, "GITHUB_HEAD_REF": "different"},
        {**PR, "GITHUB_BASE_REF": "another"},
        {**PUSH, "GITHUB_REF": "refs/heads/feature"},
        {**PUSH, "GITHUB_EVENT_NAME": "workflow_dispatch"},
    ],
)
def test_unrelated_runs_still_require_full_audit(env):
    assert not allowed(env)


def test_only_one_advisory_can_be_accepted_and_ordinary_scans_still_run():
    workflow = yaml.safe_load(
        (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf8")
    )
    job = workflow["jobs"]["pip-audit"]
    assert job["steps"][0]["with"]["fetch-depth"] == 3
    scan = job["steps"][-1]
    assert not scan.get("continue-on-error")
    assert "if python3 ../../scripts/monitor_audit.py" in scan["run"]
    assert scan["run"].count("--ignore-vuln") == 1
    assert "--ignore-vuln CVE-2026-137940" in scan["run"]
    assert "uv run --with pip-audit pip-audit\n" in scan["run"]
