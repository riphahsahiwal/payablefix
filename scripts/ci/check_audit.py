"""Reject ignored packages and audit reports from other environments."""

import json
import sys
from importlib.metadata import distributions
from pathlib import Path

from packaging.utils import canonicalize_name
from packaging.version import Version


def complete(report, installed):
    expected = {
        canonicalize_name(name): Version(version) for name, version in installed
    }
    actual = {}
    for row in report["dependencies"]:
        name = canonicalize_name(row["name"])
        if name in actual or "skip_reason" in row or row.get("vulns") != []:
            return False
        actual[name] = Version(row["version"])
    return expected.get("pillow") == Version("13.1.0.dev0") and expected == actual


if __name__ == "__main__":
    installed = [(d.metadata["Name"], d.version) for d in distributions()]
    report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if not complete(report, installed):
        raise SystemExit(
            "Audit failed or did not cover every installed package and the patched Pillow build."
        )
    print(
        f"Verified {len(installed)} installed distributions, including the upstream Pillow fix."
    )
