"""Offline integrity checks on disposable bytes. No database or provider calls."""

import hashlib
import shutil
import sys
from pathlib import Path
from uuid import UUID

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verify_backup_set import fingerprint, main, verify


@pytest.fixture
def bundle(tmp_path):
    root = tmp_path / "copy"
    folder = root / "originals" / str(UUID(int=1)) / str(UUID(int=2))
    folder.mkdir(parents=True)
    content = b"synthetic"
    original = folder / (hashlib.sha256(content).hexdigest() + ".pdf")
    original.write_bytes(content)
    (root / "database.dump").write_bytes(b"PGDMPsynthetic")
    (root / "identities.export").write_bytes(b"synthetic-identity")
    return root, original


def test_copy_is_portable_and_read_only(bundle):
    root, _ = bundle
    digest = fingerprint(root)
    other = shutil.copytree(root, root.parent / "replica")
    assert len(digest) == 64
    verify(other, digest)
    assert sorted(p.name for p in other.iterdir()) == [
        "database.dump",
        "identities.export",
        "originals",
    ]


@pytest.mark.parametrize("name", ["database.dump", "identities.export", "original"])
@pytest.mark.parametrize("change", ["delete", "modify", "empty"])
def test_damage_to_any_component_fails(bundle, name, change):
    root, original = bundle
    expected = fingerprint(root)
    file = original if name == "original" else root / name
    if change == "delete":
        file.unlink()
    elif change == "modify":
        file.write_bytes(file.read_bytes()[:-1] + b"!")
    else:
        file.write_bytes(b"")
    with pytest.raises(ValueError):
        verify(root, expected)


@pytest.mark.parametrize("name", ["database.dump", "identities.export", "original"])
def test_invalid_source_rejected_even_before_copy(bundle, name):
    root, original = bundle
    file = original if name == "original" else root / name
    file.write_bytes(b"" if name == "identities.export" else b"invalid")
    with pytest.raises(ValueError):
        fingerprint(root)


def test_changed_object_location_fails_even_for_same_bytes(bundle):
    root, original = bundle
    expected = fingerprint(root)
    original.parent.rename(original.parent.with_name(str(UUID(int=3))))
    with pytest.raises(ValueError):
        verify(root, expected)


def test_unexpected_file_and_sensitive_names_are_not_logged(bundle, capsys):
    root, _ = bundle
    expected = fingerprint(root)
    (root / "sensitive-name").write_bytes(b"private")
    assert main([str(root), "--expected", expected]) == 1
    captured = capsys.readouterr()
    for word in (
        "sensitive-name",
        "private",
        "synthetic-identity",
        str(root),
        expected,
    ):
        assert word not in captured.out + captured.err


def test_linked_directory_rejected(bundle):
    root, original = bundle
    moved = root.parent / "external"
    old = original.parent
    old.rename(moved)
    try:
        old.symlink_to(moved, target_is_directory=True)
    except OSError:
        pytest.skip("OS does not permit creating test symlinks")
    with pytest.raises(ValueError):
        fingerprint(root)


def test_unexpected_folder_or_nested_file_rejected(bundle):
    root, original = bundle
    (original.parent / "extra").mkdir()
    with pytest.raises(ValueError):
        fingerprint(root)


def test_hardlinked_object_rejected(bundle):
    root, original = bundle
    (root.parent / "external").hardlink_to(original)
    with pytest.raises(ValueError):
        fingerprint(root)


def test_empty_originals_directory_rejected(bundle):
    root, _ = bundle
    shutil.rmtree(root / "originals")
    (root / "originals").mkdir()
    with pytest.raises(ValueError):
        fingerprint(root)


def test_external_fingerprint_cannot_be_omitted(bundle):
    root, _ = bundle
    with pytest.raises(SystemExit) as exc:
        main([str(root)])
    assert exc.value.code == 2


def test_cli_comparison_requires_external_value(bundle, capsys):
    root, _ = bundle
    assert main([str(root), "--fingerprint"]) == 0
    value = capsys.readouterr().out.strip()
    assert main([str(root), "--expected", value]) == 0
    assert main([str(root), "--expected", "0" * 64]) == 1
    assert main([str(root), "--expected", ""]) == 1
