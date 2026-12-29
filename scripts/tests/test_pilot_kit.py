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
    assert (root / "Private-review.md").is_file()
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


def test_multiple_sessions_never_exclude_a_failed_exercise(tmp_path):
    a = sheet(tmp_path).rename(tmp_path / "a.csv")
    b = sheet(tmp_path, lambda rows: rows[2].__setitem__(3, "stopped"))
    report = kit.summarize([a, b])
    assert report["sessions"] == 2 and report["complete_sessions"] == 1
    assert report["pairs"] == 9 and "time_target" not in report
    assert report["cases"]["C"]["stopped"] == 1
    assert report["next_steps"]["C"] == "investigate_stop"
    assert "a.csv" not in str(report)


def test_each_complete_session_must_hit_the_time_goal(tmp_path):
    a = sheet(tmp_path).rename(tmp_path / "a.csv")
    with pytest.raises(ValueError):
        kit.summarize([a, a])
    b = sheet(tmp_path, lambda rows: [r.__setitem__(2, "41") for r in rows])
    report = kit.summarize([a, b])
    assert report["meeting_target"] == 1 and report["time_target"] is False
    assert report["cases"]["A"]["correct"] == 2


def test_cleanup_requires_reconciled_external_records_and_protected_shared_members(
    tmp_path,
):
    root = tmp_path / "packet"
    kit.prepare(root)
    doc = kit.read_closeout(root / "closeout.json")
    assert "shared_identities_preserved" in kit.outstanding(doc)
    closed = dict.fromkeys(doc, True)
    assert kit.outstanding(closed) == []
    for key in doc:
        assert kit.outstanding(closed | {key: False}) == [key]
    with pytest.raises(ValueError):
        kit.outstanding(closed | {"email": "private"})
    with pytest.raises(ValueError):
        kit.outstanding(closed | {"shared_identities_preserved": 1})
    (root / "closeout.json").write_text(
        '{"deleted":true,"deleted":true}', encoding="utf8"
    )
    with pytest.raises(ValueError):
        kit.read_closeout(root / "closeout.json")


def test_facilitator_reruns_missing_evidence_and_separates_harm_from_delay(tmp_path):
    a = sheet(tmp_path).rename(tmp_path / "a.csv")

    def revise(rows):
        rows[0][3] = "wrong"
        rows[1][3] = "assisted"
        rows[2][1] = ""
        rows[3][2] = "41"
        rows[4][4] = "2"

    b = sheet(tmp_path, revise)
    result = kit.summarize([a, b])
    assert result["next_steps"] == {
        "A": "review_error",
        "B": "repeat_unassisted",
        "C": "record_missing_pair",
        "D": "review_time",
        "E": "review_corrections",
    }
    assert result["cases"]["C"]["measured"] == 1
    assert result["cases"]["D"]["below_target"] == 1
    assert "time_target" not in result
    assert kit.summarize([a])["next_steps"] == {}


def test_facilitator_summary_marks_between_one_and_three_complete_sessions(tmp_path):
    def worksheet(index, edit=None):
        return sheet(tmp_path, edit).rename(tmp_path / f"{index}.csv")

    group = [worksheet(i) for i in range(3)]
    result = kit.summarize(group)
    assert result["practice"] == {
        "within_size": True,
        "ready_for_debrief": True,
        "invited": False,
        "release_authorized": False,
    }
    extra = worksheet(4)
    assert not kit.summarize([*group, extra])["practice"]["ready_for_debrief"]
    incomplete = worksheet(5, lambda r: r[1].__setitem__(3, "stopped"))
    assert not kit.summarize([group[0], incomplete])["practice"]["ready_for_debrief"]
