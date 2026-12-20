"""Each benchmark must probe damaged scans using the selected OCR backend."""

import json
import sys

import pytest
from eval import run_27pct


@pytest.mark.parametrize("result,exit_status", [("fail-safe", 0), ("WRONG_ERROR", 1)])
def test_corrupt_probe_uses_selected_engine(tmp_path, monkeypatch, result, exit_status):
    (tmp_path / "labels.json").write_text(
        json.dumps({"cases": [], "seed": 27, "dataset_version": "test"})
    )
    invocations = []

    def worker(env, args):
        mode = args[args.index("--mode") + 1]
        if mode == "prepare_large":
            return {"mode": mode, "result": "ready"}
        if mode in ("probe_reuse", "probe_large"):
            return {"mode": mode, "result": "ok"}
        if mode == "probe_corrupt":
            invocations.append((env["OCR_ENGINE"], args))
            return {"mode": mode, "result": result}
        return {"mode": mode, "result": "fail-safe"}

    monkeypatch.setattr(run_27pct, "_run_worker", worker)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "run",
            "--probes-only",
            "--dataset",
            str(tmp_path),
            "--out",
            str(tmp_path),
            "--engines",
            "rapidocr",
        ],
    )
    assert run_27pct.main() == exit_status
    assert len(invocations) == 1
    engine, args = invocations[0]
    assert engine == "rapidocr"
    assert args[args.index("--engine") + 1] == engine
