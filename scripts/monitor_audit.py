"""Temporary owner acceptance for one Pillow advisory on the monitoring PR."""

import os
import subprocess
from datetime import UTC, datetime
from pathlib import Path

BASE = "2dbb2fba70c0ee0dd9b69e32d9bf481a7e7b7f9f"
REVIEWED = "da2fade07a627279f3ec49acfcbae9ba68b9edd5"
APPS = "84bec4e62a26664f0d2c2b7d17888596a6e3116c"
EXPIRES = datetime(2026, 12, 25, tzinfo=UTC)


def permitted(env, now, parents, tip_parents, apps):
    if (
        now >= EXPIRES
        or env.get("GITHUB_REPOSITORY") != "riphahsahiwal/payablefix"
        or len(parents) != 2
        or parents[0] != BASE
        or tip_parents != [REVIEWED]
        or apps != APPS
    ):
        return False
    event = env.get("GITHUB_EVENT_NAME")
    ref = env.get("GITHUB_REF")
    return (event == "push" and ref == "refs/heads/main") or (
        event == "pull_request"
        and ref == "refs/pull/19/merge"
        and env.get("GITHUB_HEAD_REF") == "codex/monitoring-continuity"
        and env.get("GITHUB_BASE_REF") == "main"
    )


def git(*args):
    return subprocess.check_output(
        ["git", *args],
        cwd=Path(__file__).resolve().parents[1],
        text=True,
        stderr=subprocess.DEVNULL,
        timeout=10,
    ).strip()


def main():
    # Any mismatch leaves the default unfiltered pip-audit invocation in CI.
    try:
        return permitted(
            os.environ,
            datetime.now(UTC),
            git("show", "-s", "--format=%P", "HEAD").split(),
            git("show", "-s", "--format=%P", "HEAD^2").split(),
            git("rev-parse", "HEAD:apps"),
        )
    except (OSError, subprocess.SubprocessError):
        return False


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
