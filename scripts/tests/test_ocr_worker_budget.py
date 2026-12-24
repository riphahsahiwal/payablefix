"""Check resource controls on the isolated Linux OCR evaluations."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def test_worker_and_recapture_use_the_same_native_memory_policy():
    workflow = yaml.safe_load((ROOT / ".github/workflows/ci.yml").read_text(encoding="utf8"))
    scan = workflow["jobs"]["scan-evaluation"]
    workers = [
        step for step in scan["steps"]
        if any(name in step.get("run", "") for name in ("run_27pct.py", "check_rescans.py"))
    ]
    assert len(workers) == 2
    assert "--require-accuracy" in workers[0]["run"]
    for step in workers:
        settings = step["env"]
        assert settings["MALLOC_MMAP_THRESHOLD_"] == "131072"
        assert settings["MALLOC_TRIM_THRESHOLD_"] == "131072"
        assert settings["MALLOC_ARENA_MAX"] == "2"
        assert settings["OPENBLAS_NUM_THREADS"] == "1"
    assert "MALLOC_MMAP_THRESHOLD_" not in workflow.get("env", {})
    assert "MALLOC_MMAP_THRESHOLD_" not in scan.get("env", {})
