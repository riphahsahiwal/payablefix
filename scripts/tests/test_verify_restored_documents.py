"""Tests for scripts/verify-restored-documents.py.

No database needed: the pure helpers are exercised over a temp storage
directory and synthetic invoice rows. The production change these tests
guard is the P1 drill gap (2026-11-22): the per-invoice file check
covered 0 documents because every dev invoice had storage_path NULL,
and the 2026-11-22 baseline re-run showed the check failing 13/13
when the shared dev DB held storage_paths pointing at another
worktree's storage dir. The verifier must therefore classify rows as
in-scope (under the backed-up storage root) vs out-of-scope, fail only
on in-scope missing/mismatch, and report out-of-scope separately.
"""

import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from verify_restored_documents import (
    check_documents,
    compare_counts,
    parse_manifest_counts,
    relative_key,
)


def _row(invoice_id, sha, path):
    return {"id": invoice_id, "file_sha256": sha, "storage_path": path}


def test_relative_key_in_scope_returns_path_relative_to_source_root(tmp_path):
    source_root = tmp_path / "storage"
    recorded = str(source_root / "invoice-originals" / "abc.pdf")
    assert relative_key(recorded, source_root) == Path("invoice-originals/abc.pdf")


def test_relative_key_out_of_scope_returns_none(tmp_path):
    source_root = tmp_path / "storage"
    other_root = tmp_path / "other-worktree" / "storage"
    recorded = str(other_root / "invoice-originals" / "abc.pdf")
    assert relative_key(recorded, source_root) is None


def test_check_documents_all_in_scope_ok(tmp_path):
    source_root = tmp_path / "storage"
    drill_root = tmp_path / "drill-storage"
    target = drill_root / "invoice-originals"
    target.mkdir(parents=True)
    data = b"synthetic invoice bytes"
    (target / "a.pdf").write_bytes(data)
    sha = hashlib.sha256(data).hexdigest()
    rows = [_row("id-1", sha, str(source_root / "invoice-originals" / "a.pdf"))]
    result = check_documents(rows, drill_root, source_root)
    assert result == {
        "checked": 1,
        "missing": 0,
        "mismatched": 0,
        "out_of_scope": 0,
        "details": [],
    }


def test_check_documents_missing_file_is_reported_not_silent(tmp_path):
    source_root = tmp_path / "storage"
    drill_root = tmp_path / "drill-storage"
    (drill_root / "invoice-originals").mkdir(parents=True)
    rows = [
        _row(
            "id-1",
            "0" * 64,
            str(source_root / "invoice-originals" / "gone.pdf"),
        )
    ]
    result = check_documents(rows, drill_root, source_root)
    assert result["checked"] == 1
    assert result["missing"] == 1
    assert result["mismatched"] == 0
    assert result["out_of_scope"] == 0
    assert "MISSING" in result["details"][0]
    assert "gone.pdf" not in result["details"][0]


def test_check_documents_hash_mismatch_is_reported(tmp_path):
    source_root = tmp_path / "storage"
    drill_root = tmp_path / "drill-storage"
    target = drill_root / "invoice-originals"
    target.mkdir(parents=True)
    (target / "a.pdf").write_bytes(b"different bytes")
    rows = [
        _row(
            "id-1",
            hashlib.sha256(b"expected bytes").hexdigest(),
            str(source_root / "invoice-originals" / "a.pdf"),
        )
    ]
    result = check_documents(rows, drill_root, source_root)
    assert result["checked"] == 1
    assert result["missing"] == 0
    assert result["mismatched"] == 1
    assert "MISMATCH" in result["details"][0]


def test_check_documents_out_of_scope_rows_do_not_count_as_missing(tmp_path):
    source_root = tmp_path / "storage"
    drill_root = tmp_path / "drill-storage"
    (drill_root / "invoice-originals").mkdir(parents=True)
    other_root = tmp_path / "other-worktree" / "storage"
    rows = [
        _row(
            "id-1",
            "0" * 64,
            str(other_root / "invoice-originals" / "elsewhere.pdf"),
        )
    ]
    result = check_documents(rows, drill_root, source_root)
    assert result == {
        "checked": 0,
        "missing": 0,
        "mismatched": 0,
        "out_of_scope": 1,
        "details": [],
    }


def test_parse_manifest_counts_reads_tables_section():
    manifest = (
        "backup: 20261122-120000 (UTC)\n"
        "source_db: ap_invoice_dev\n"
        "dump_sha256: abc\n"
        "[tables]\n"
        "invoices: 35\n"
        "audit_events: 136\n"
        "vendors: 21\n"
        "[migrations]\n"
        "20261114120000_v1_core_schema.sql\n"
    )
    counts, migrations = parse_manifest_counts(manifest)
    assert counts == {"invoices": 35, "audit_events": 136, "vendors": 21}
    assert migrations == ["20261114120000_v1_core_schema.sql"]


def test_parse_manifest_counts_without_sections_returns_empty():
    counts, migrations = parse_manifest_counts(
        "backup: old\nsource_db: ap_invoice_dev\ndump_sha256: abc\n"
    )
    assert counts == {}
    assert migrations == []


def test_compare_counts_reports_every_mismatch():
    diffs = compare_counts(
        {"invoices": 35, "vendors": 21},
        {"invoices": 34, "vendors": 21, "tenants": 2},
    )
    assert diffs == [
        "MISMATCH invoices: expected=35 restored=34",
        "MISMATCH tenants: expected=None restored=2",
    ]


def test_compare_counts_empty_when_identical():
    assert compare_counts({"a": 1}, {"a": 1}) == []


def test_incomplete_or_ambiguous_manifests_fail_closed():
    import pytest

    first = "20261125120000_p5_financial_policy.sql"
    second = "20261125120000_session_revocation.sql"
    tables = "[tables]\ninvoices: 1\n"
    migrations = f"[migrations]\n{first}\n"
    assert parse_manifest_counts(tables + migrations + second) == (
        {"invoices": 1},
        [first, second],
    )
    for text in (
        "",
        tables,
        migrations,
        "[tables]\n" + migrations,
        tables + "[migrations]\n",
        tables * 2 + migrations,
        tables + migrations * 2,
        tables + migrations + first,
        tables + migrations + "../private.sql",
        migrations + tables,
        tables + "invoices: 0\n" + migrations,
        tables + "vendors: -1\n" + migrations,
        tables + "vendors: unknown\n" + migrations,
        tables + "bad line\n" + migrations,
        "[table]\n" + migrations,
    ):
        with pytest.raises(ValueError):
            parse_manifest_counts(text)


def test_document_copy_rejects_parent_paths_and_directories(tmp_path):
    root = tmp_path / "copy"
    root.mkdir()
    outside = tmp_path / "outside.pdf"
    outside.write_bytes(b"test")
    digest = hashlib.sha256(b"test").hexdigest()
    for path in (root / ".." / "outside.pdf", root):
        result = check_documents([_row("private", digest, str(path))], root, root)
        assert result["missing"] == 1
        assert "private" not in str(result["details"])


def test_document_copy_rejects_linked_folders(tmp_path):
    import pytest

    root = tmp_path / "copy"
    root.mkdir()
    outside = tmp_path / "separate"
    outside.mkdir()
    (outside / "doc.pdf").write_bytes(b"test")
    try:
        (root / "folder").symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("directory symlinks unavailable on this host")
    row = _row(
        "private", hashlib.sha256(b"test").hexdigest(), str(root / "folder/doc.pdf")
    )
    assert check_documents([row], root, root)["missing"] == 1


def test_unverifiable_manifest_stops_before_database_access(
    tmp_path, monkeypatch, capsys
):
    from unittest.mock import Mock

    from verify_restored_documents import check_manifest

    driver = Mock()
    monkeypatch.setitem(sys.modules, "psycopg", driver)
    manifest = tmp_path / "MANIFEST.txt"
    for body in ("backup: old", "[tables]\nprivate: 1\n", "[migrations]\nprivate"):
        manifest.write_text(body)
        assert check_manifest(manifest, "unused") == 1
        driver.connect.assert_not_called()
        assert "private" not in capsys.readouterr().out


def test_strict_mode_rejects_one_unrecorded_path_alongside_good_copy(
    tmp_path, monkeypatch
):
    from unittest.mock import MagicMock

    from verify_restored_documents import main

    driver = MagicMock()
    monkeypatch.setitem(sys.modules, "psycopg", driver)
    cur = driver.connect.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
    cur.fetchone.return_value = {"n": 1}
    stored = tmp_path / "sample.pdf"
    stored.write_bytes(b"dummy")
    cur.fetchall.return_value = [
        _row("id", hashlib.sha256(b"dummy").hexdigest(), str(stored))
    ]
    args = ["unused", str(tmp_path), str(tmp_path)]
    assert main(args) == 0
    assert main([*args, "--strict"]) == 1
    cur.fetchone.return_value = {"n": 0}
    assert main([*args, "--strict"]) == 0
