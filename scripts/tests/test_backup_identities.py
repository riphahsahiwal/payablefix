"""Synthetic regression cases for the historical two-seat recovery check."""

import hashlib
import runpy
from pathlib import Path
from unittest.mock import Mock
from uuid import UUID

import pytest

script = runpy.run_path(
    str(Path(__file__).resolve().parents[1] / "rehearse-json-backup.py")
)
tenant = script["PILOT_TENANT"]
a, b = str(UUID(int=77)), str(UUID(int=78))
members = [
    {"user_id": a, "tenant_id": tenant, "role": "approver"},
    {"user_id": b, "tenant_id": tenant, "role": "ap_clerk"},
]
users = [
    {"id": a, "email": "a@example.invalid"},
    {"id": b, "email": "b@example.invalid"},
]
actual = [(UUID(a), users[0]["email"]), (UUID(b), users[1]["email"])]
identities = [(UUID(a), "email"), (UUID(b), "email")]
lookup = [(users[0]["email"],)]


def test_order_independent_mapping():
    assert script["pilot_seats"](members[::-1]) == (a, b)
    assert script["identities_match"](users, actual[::-1], identities, lookup, a, b)


@pytest.mark.parametrize(
    "bad",
    [
        members[:1],
        members + members,
        [members[0], dict(members[1], role="approver")],
        [members[0], dict(members[1], user_id=a)],
        [members[0], dict(members[1], tenant_id=str(UUID(int=7)))],
    ],
)
def test_refuse_ambiguous_or_incomplete_snapshot(bad):
    with pytest.raises(SystemExit):
        script["pilot_seats"](bad)


@pytest.mark.parametrize(
    "records,links,emails",
    [
        ([(a, actual[1][1]), (b, actual[0][1])], identities, lookup),
        (actual, [identities[0]] * 2, lookup),
        (actual, [(a, "email"), (b, "other")], lookup),
        (actual, identities, [(actual[1][1],)]),
        (actual, identities, []),
        (actual[:1], identities, lookup),
        (actual * 2, identities, lookup),
    ],
)
def test_reject_inconsistent_identity_mappings(records, links, emails):
    assert not script["identities_match"](users, records, links, emails, a, b)


def test_never_echo_connection_details(monkeypatch, tmp_path):
    for name in ("PGURL", "SUPABASE_URL", "SUPABASE_DB_URL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("DATABASE_URL", "synthetic-private-value")
    with pytest.raises(SystemExit) as exc:
        script["check_guards"](tmp_path)
    assert "synthetic-private-value" not in str(exc.value)


@pytest.mark.parametrize(("fail_at", "drop_count"), [(1, 0), (2, 1), (3, 2)])
def test_cleanup_cannot_drop_preexisting_scratch_targets(fail_at, drop_count):
    database = Mock()
    database.execute.side_effect = [None] * (fail_at - 1) + [
        ValueError("already exists")
    ]
    targets = script["ScratchTargets"]()
    if fail_at < 3:
        with pytest.raises(ValueError):
            targets.create(database)
    else:
        targets.create(database)
    assert database.execute.call_count == min(2, fail_at)
    for call in database.execute.call_args_list:
        assert "CREATE " in str(call.args[0])
    cleanup = Mock()
    targets.cleanup(cleanup)
    assert cleanup.execute.call_count == drop_count
    if drop_count:
        assert "DROP DATABASE" in str(cleanup.execute.call_args_list[0].args[0])
    if drop_count == 2:
        assert "DROP ROLE" in str(cleanup.execute.call_args_list[1].args[0])


@pytest.mark.parametrize(
    "fault", ["none", "empty", "corrupt", "duplicate", "escape", "missing"]
)
def test_historical_inventory_fails_before_any_database_access(tmp_path, fault):
    digest = hashlib.sha256(b"fixture").hexdigest()
    files = []
    for i in range(41):
        file = tmp_path / f"file-{i}"
        file.write_bytes(b"fixture")
        files.append(f"{digest}  {file.name}  7 B")
    if fault == "none":
        assert script["verify_inventory"](tmp_path, files) == 41
        return
    if fault == "empty":
        files.clear()
    if fault == "corrupt":
        file.write_bytes(b"changed")
    if fault == "duplicate":
        files[0] = files[1]
    if fault == "escape":
        files[0] = f"{digest}  ../outside  7 B"
    if fault == "missing":
        files.pop()
    with pytest.raises(SystemExit):
        script["verify_inventory"](tmp_path, files)
