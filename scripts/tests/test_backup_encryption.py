"""Run real age processes with disposable identities and synthetic files only."""

import hashlib
import io
import json
import os
import sys
import tarfile
from pathlib import Path
from uuid import UUID

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import backup_encryption as enc
from verify_backup_set import fingerprint


@pytest.fixture
def tools():
    return enc.Age(Path(os.environ["PAYABLEFIX_AGE_DIR"]))


@pytest.fixture
def sample(tmp_path):
    source = tmp_path / "source"
    originals = source / "originals" / str(UUID(int=11)) / str(UUID(int=22))
    originals.mkdir(parents=True)
    content = b"PRIVATE_SYNTHETIC_DOCUMENT" * 5000
    (originals / (hashlib.sha256(content).hexdigest() + ".txt")).write_bytes(content)
    (source / "database.dump").write_bytes(b"PGDMPsynthetic")
    (source / "identities.export").write_bytes(b"SYNTHETIC_IDENTITY")
    return source


def test_archive_recovers_only_with_the_corresponding_key(tools, sample, tmp_path):
    identity = tools.disposable()
    recipient = tools.recipient(identity)
    output = tmp_path / "bundle.tar.age"
    expected = fingerprint(sample)
    digest = tools.seal(sample, recipient, output, expected)
    cipher = output.read_bytes()
    assert cipher.startswith(b"age-encryption.org/v1")
    assert digest == hashlib.sha256(cipher).hexdigest()
    assert all(
        value not in cipher
        for value in [
            b"PRIVATE_SYNTHETIC_DOCUMENT",
            b"SYNTHETIC_IDENTITY",
            b"database.dump",
            b"AGE-SECRET-KEY",
        ]
    )
    replica = tmp_path / "restored"
    other = enc.Age(tools.directory)
    other.recover_fixture(output, identity, replica, sample, expected, digest)
    assert fingerprint(replica) == expected
    with pytest.raises(enc.CheckFailed):
        other.recover_fixture(
            output, tools.disposable(), tmp_path / "wrong", sample, expected, digest
        )
    assert not (tmp_path / "wrong").exists()


@pytest.mark.parametrize(
    "case", ["flip", "truncate", "append", "wrong-digest", "wrong-expected"]
)
def test_failed_check_never_publishes_a_partial_copy(tools, sample, tmp_path, case):
    identity = tools.disposable()
    encrypted = tmp_path / "bundle.tar.age"
    expected = fingerprint(sample)
    digest = tools.seal(sample, tools.recipient(identity), encrypted, expected)
    data = bytearray(encrypted.read_bytes())
    if case == "flip":
        data[-1] ^= 1
    if case == "truncate":
        del data[-20:]
    if case == "append":
        data.extend(b"unexpected")
    if case == "wrong-expected":
        expected = "0" * 64
    if case == "wrong-digest":
        digest = "0" * 64
    else:
        digest = hashlib.sha256(data).hexdigest()
    encrypted.write_bytes(data)
    out = tmp_path / "copy"
    with pytest.raises(enc.CheckFailed):
        tools.recover_fixture(encrypted, identity, out, sample, expected, digest)
    assert not out.exists()


def test_existing_destination_and_incomplete_source_are_protected(
    tools, sample, tmp_path
):
    output = tmp_path / "archive.age"
    output.write_bytes(b"do not overwrite")
    recipient = tools.recipient(tools.disposable())
    digest = fingerprint(sample)
    with pytest.raises(FileExistsError):
        tools.seal(sample, recipient, output, digest)
    assert output.read_bytes() == b"do not overwrite"
    with pytest.raises(ValueError):
        tools.seal(sample, recipient, sample / "inside.age", digest)
    (sample / "identities.export").unlink()
    with pytest.raises(ValueError):
        tools.seal(sample, recipient, tmp_path / "incomplete.age", digest)
    assert not (tmp_path / "incomplete.age").exists()


def test_identity_is_never_in_process_arguments_or_error_text(
    tools, monkeypatch, capsys
):
    key = tools.disposable()
    secret = next(
        line for line in key.splitlines() if line.startswith(b"AGE-SECRET-KEY")
    )
    original = enc.subprocess.Popen

    def guard(command, *args, **kwargs):
        assert secret not in repr(command).encode()
        assert secret not in repr(kwargs.get("env", {})).encode()
        assert not kwargs.get("shell")
        return original(command, *args, **kwargs)

    monkeypatch.setattr(enc.subprocess, "Popen", guard)
    assert tools.recipient(key)
    with pytest.raises(enc.CheckFailed) as err:
        tools.recipient(secret[:-6] + b"BAD")
    captured = capsys.readouterr()
    assert secret[:35] not in (repr(err.value) + captured.err + captured.out).encode()


@pytest.mark.parametrize(
    "value",
    [b"AGE-PLUGIN-TEST-1abc", b"unknown", b"", b"AGE-SECRET-KEY-PQ-1fake\nsecond"],
)
def test_unknown_identity_types_rejected_before_process(tools, monkeypatch, value):
    monkeypatch.setattr(
        enc.subprocess,
        "Popen",
        lambda *a, **k: pytest.fail("invalid input reached executable"),
    )
    with pytest.raises(enc.CheckFailed):
        tools.recipient(value)


def test_unexpected_archive_member_refused_without_extraction(tools, tmp_path, sample):
    key = tools.disposable()
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w") as tf:
        info = tarfile.TarInfo("../outside")
        info.size = 2
        tf.addfile(info, io.BytesIO(b"no"))
    cipher = tools.encrypt_sample(tools.recipient(key), raw.getvalue())
    path = tmp_path / "unsafe.age"
    path.write_bytes(cipher)
    with pytest.raises(enc.CheckFailed):
        tools.recover_fixture(
            path,
            key,
            tmp_path / "out",
            sample,
            fingerprint(sample),
            hashlib.sha256(cipher).hexdigest(),
        )
    assert not (tmp_path / "outside").exists() and not (tmp_path / "out").exists()


def test_sample_challenge_reopened_in_new_process_and_keys_are_not_stored(
    tools, tmp_path
):
    key = tools.disposable()
    pub = tools.recipient(key)
    proof = tmp_path / "synthetic.age"
    receipt = tools.challenge(proof, pub)
    independent = enc.Age(tools.directory)
    independent.confirm(proof, key, receipt)
    with pytest.raises(enc.CheckFailed):
        independent.confirm(proof, tools.disposable(), receipt)
    with pytest.raises(enc.CheckFailed):
        independent.confirm(proof, key, {**receipt, "plaintext_sha256": "0" * 64})
    with pytest.raises(FileExistsError):
        tools.challenge(proof, pub)
    assert set(tmp_path.iterdir()) == {proof}
    assert "SECRET" not in json.dumps(receipt)
    assert receipt["kind"] == "synthetic-key-check-v1"


def test_public_challenge_and_independent_compare(tools, tmp_path, capsys):
    key = tools.disposable()
    public = tmp_path / "recipient.txt"
    public.write_bytes(tools.recipient(key))
    path = tmp_path / "test.age"
    receipt = tmp_path / "receipt.json"
    recovered = tmp_path / "recovered"
    generate = [
        "challenge",
        "--tools",
        str(tools.directory),
        "--recipient-file",
        str(public),
        "--output",
        str(path),
        "--receipt",
        str(receipt),
    ]
    compare = [
        "compare",
        "--recovered",
        str(recovered),
        "--encrypted",
        str(path),
        "--receipt",
        str(receipt),
    ]
    assert enc.main(generate) == 0
    assert enc.main(generate) == 1
    assert enc.main(compare) == 1
    restored = enc.subprocess.run(
        [tools.age, "--decrypt", "-i", "-", str(path)],
        input=key,
        capture_output=True,
        check=True,
        timeout=30,
    )
    recovered.write_bytes(restored.stdout)
    assert enc.main(compare) == 0
    recovered.write_bytes(b"different")
    assert enc.main(compare) == 1
    recovered.write_bytes(restored.stdout)
    path.write_bytes(b"damaged")
    assert enc.main(compare) == 1
    captured = capsys.readouterr()
    assert "AGE-SECRET" not in captured.out + captured.err
    assert public.read_text().strip() not in captured.out + captured.err


def test_reject_bad_recipient_without_creating_files(tools, tmp_path):
    invalid = tmp_path / "public.txt"
    invalid.write_bytes(b"unrecognized recipient")
    out = tmp_path / "test.age"
    receipt = tmp_path / "receipt.json"
    assert (
        enc.main(
            [
                "challenge",
                "--tools",
                str(tools.directory),
                "--recipient-file",
                str(invalid),
                "--output",
                str(out),
                "--receipt",
                str(receipt),
            ]
        )
        == 1
    )
    assert not out.exists() and not receipt.exists()


def test_recovered_directory_must_be_new(tools, sample, tmp_path):
    identity = tools.disposable()
    cipher = tmp_path / "sample.age"
    digest = fingerprint(sample)
    receipt = tools.seal(sample, tools.recipient(identity), cipher, digest)
    restore = tmp_path / "existing"
    restore.mkdir()
    sentinel = restore / "keep"
    sentinel.write_bytes(b"untouched")
    with pytest.raises(FileExistsError):
        tools.recover_fixture(cipher, identity, restore, sample, digest, receipt)
    assert sentinel.read_bytes() == b"untouched" and list(restore.iterdir()) == [
        sentinel
    ]


def test_retention_rotation(tools, monkeypatch):
    from rotation_drill import rehearse

    restored = []
    recover = tools.recover_fixture

    def track(path, identity, target, source, expected, digest):
        recover(path, identity, target, source, expected, digest)
        if target.name.startswith("restore-"):
            restored.append(int(source.name.split("-")[-1]))

    monkeypatch.setattr(tools, "recover_fixture", track)
    result = rehearse(tools)
    assert sorted(restored) == [7, 14, 21, 28, *range(29, 36)]
    assert result == {
        "synthetic": True,
        "daily": 7,
        "weekly": 4,
        "recovered": 11,
        "rollback_verified": True,
        "live_ready": False,
    }
