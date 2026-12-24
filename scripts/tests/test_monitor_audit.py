"""The monitoring-only waiver must never apply to the application."""

import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/ci"))
from check_audit import complete


def test_lock_excludes_the_affected_pillow_build():
    lock = tomllib.loads((ROOT / "apps/api/uv.lock").read_text(encoding="utf8"))
    (pillow,) = (p for p in lock["package"] if p["name"] == "pillow")
    assert pillow["version"] == "13.1.0.dev0"
    assert "f1d7ae17507a9131ee5f7599dd045a6ef4d40e08" in pillow["source"]["url"]
    assert (
        pillow["sdist"]["hash"]
        == "sha256:df52016021bf423b62e56a09d5feb303d3ff429c320df4b2dbe7dff6bff25e05"
    )


@pytest.mark.parametrize(
    "case", ["skipped", "missing", "old", "finding", "wrong-version", "complete"]
)
def test_source_build_cannot_disappear_from_audit(case):
    installed = [("Web_Lib", "2.0"), ("Pillow", "13.1.0.dev0")]
    row = {"name": "pillow", "version": "13.1.0.dev0", "vulns": []}
    rows = [{"name": "web-lib", "version": "2.0", "vulns": []}, row]
    if case == "skipped":
        row["skip_reason"] = "unknown package"
    elif case == "missing":
        rows.remove(row)
    elif case == "old":
        installed[1] = ("pillow", "13.0.0")
        row["version"] = "13.0.0"
    elif case == "finding":
        rows[0]["vulns"] = [{"id": "test"}]
    elif case == "wrong-version":
        rows[0]["version"] = "0.0.0"
    assert complete({"dependencies": rows}, installed) == (case == "complete")
