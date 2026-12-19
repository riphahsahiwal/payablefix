"""The permissions command must refuse unknown targets before starting psql."""

import sys
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ci"))
import release_schema as schema


@pytest.mark.parametrize(
    "db", ["postgres", "ap_invoice_dev", "postgresql://example.invalid/test"]
)
def test_no_external_or_development_targets(db, monkeypatch):
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    with patch.object(schema.subprocess, "run") as run:
        with pytest.raises(SystemExit):
            schema.policy(database=db, files=14)
        run.assert_not_called()


def test_no_local_permission_run(monkeypatch):
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    with patch.object(schema.subprocess, "run") as run:
        with pytest.raises(SystemExit):
            schema.policy(files=14)
        run.assert_not_called()


@pytest.mark.parametrize("files", [14, 21])
def test_restoration_targets_only_the_disposable_copy(files, monkeypatch):
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    with patch.object(schema.subprocess, "run") as run:
        run.return_value.returncode = 0
        schema.policy(database=schema.RESTORED, files=files)
        command = run.call_args.args[0]
        assert command[command.index("-d") + 1] == schema.RESTORED
        assert f"commit_permissions_for={schema.RESTORED}" in command
        assert f"commit_schema_files={files}" in command
        assert schema.DB not in command
