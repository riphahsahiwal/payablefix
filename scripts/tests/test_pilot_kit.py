"""Synthetic, offline rehearsal. No sign-ins, invites or exports from the service."""

import csv
import sys
from pathlib import Path

import pymupdf
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pilot_kit as kit


def test_participant_packet_uses_private_local_files_only(tmp_path):
    root = tmp_path / "practice"
    kit.prepare(root)
    folder = root / "participant"
    html = (folder / "Start.html").read_text(encoding="utf8")
    assert "default-src 'none'" in html and "TRIAL-GRN-001" in html
    assert all(
        term not in html.lower()
        for term in (
            "https:",
            "http:",
            "<script",
            "<form",
            "overcharge",
            "duplicate invoice",
            "unknown vendor",
        )
    )
    pdfs = sorted(folder.glob("*.pdf"))
    assert len(pdfs) == 5 and len({p.read_bytes() for p in pdfs}) == 5
    for p, amount in zip(
        pdfs, ["12500.00", "14500.00", "12500.00", "30000.00", "2000.00"], strict=True
    ):
        assert p.name in html
        with pymupdf.open(p) as pdf:
            page = pdf[0].get_text()
            assert "DO NOT PAY" in page and amount in page
    assert len(list(folder.iterdir())) == 6
    assert (root / "Facilitator.md").is_file()
    template = root / "session.csv"
    with template.open(encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 5
    assert kit.score(template) == {"complete": False, "pairs": 0}
    with pytest.raises(FileExistsError):
        kit.prepare(root)


def sheet(tmp_path, edit=None):
    rows = [[k, "100", "40", "correct", "0"] for k in "ABCDE"]
    if edit:
        edit(rows)
    p = tmp_path / "timing.csv"
    with p.open("w", newline="", encoding="utf8") as f:
        writer = csv.writer(f)
        writer.writerow(kit.FIELDS)
        writer.writerows(rows)
    return p


def test_only_five_matched_correct_cases_can_meet_the_target(tmp_path):
    result = kit.score(sheet(tmp_path))
    assert (
        result["pairs"] == 5
        and result["time_target"]
        and result["reduction_pct"] == "60.00"
    )
    for mark in ["wrong", "assisted", "stopped"]:
        data = kit.score(
            sheet(tmp_path, lambda r, value=mark: r[0].__setitem__(3, value))
        )
        assert not data["complete"] and "time_target" not in data
    slower = kit.score(sheet(tmp_path, lambda r: [v.__setitem__(2, "120") for v in r]))
    assert not slower["time_target"] and slower["reduction_pct"] == "-20.00"


@pytest.mark.parametrize(
    "field,value",
    [
        (0, "B"),
        (0, "PRIVATE"),
        (1, "0"),
        (2, "-3"),
        (2, "=44"),
        (2, "1e8"),
        (3, "ok"),
        (4, "-1"),
    ],
)
def test_reject_untrusted_or_ambiguous_input(tmp_path, field, value):
    with pytest.raises(ValueError):
        kit.score(sheet(tmp_path, lambda r: r[0].__setitem__(field, value)))


def test_missing_or_extra_rows_fail(tmp_path):
    for edit in [
        lambda r: r.pop(),
        lambda r: r.append(r[0]),
        lambda r: r[0].append("private"),
    ]:
        with pytest.raises(ValueError):
            kit.score(sheet(tmp_path, edit))
