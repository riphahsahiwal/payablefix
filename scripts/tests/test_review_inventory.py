"""Review only local migration file identities and budget inputs."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def test_separate_hosted_ledger_from_local_stub_and_check_every_file():
    import review_inventory as inv

    names = inv.hosted()
    assert len(names) == 21 and not any("auth_stub" in x for x in names)
    observed = list(names[:14])
    diff = inv.compare(observed)
    assert diff["missing"] == list(names[14:])
    assert diff["unknown_count"] == 0 and diff["prefix"] and not diff["matches"]
    assert inv.compare(list(names))["matches"]
    broken = observed[:-2] + [observed[-1], "private-sentinel"]
    result = inv.compare(broken)
    assert not result["prefix"] and result["unknown_count"] == 1
    assert "private-sentinel" not in str(result)
    with pytest.raises(ValueError):
        inv.compare(observed + observed[:1])


def test_planned_traffic_requires_known_headroom_and_billing_protection():
    import review_inventory as inv

    budget = {
        "bytes_left": 1000,
        "reserve_bytes": 100,
        "bytes_per_probe": 10,
        "windows": 28,
        "build_minutes_left": 100,
        "build_minutes_needed": 20,
        "billing_blocked": True,
    }
    assert inv.cost(budget) == {
        "blockers": [],
        "planned_bytes": 280,
        "remaining_after_reserve": 620,
    }
    for field, value in (
        ("bytes_left", 379),
        ("bytes_left", None),
        ("build_minutes_left", 19),
        ("billing_blocked", False),
        ("bytes_per_probe", None),
    ):
        assert inv.cost(budget | {field: value})["blockers"]
    for value in (-1, False, "10", 1.5):
        with pytest.raises(ValueError):
            inv.cost(budget | {"bytes_left": value})
    with pytest.raises(ValueError):
        inv.cost(budget | {"extra": 1})
