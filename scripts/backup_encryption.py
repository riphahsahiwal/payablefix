"""Exercise age with bounded synthetic sets. Never export data or store identities.

The operator challenge uses a public recipient only. The operator performs
decryption separately with age and supplies only the recovered random sample.
"""

import argparse
import hashlib
import io
import json
import os
import re
import secrets
import subprocess
import sys
import tarfile
from pathlib import Path

from verify_backup_set import verify

MAX_FIXTURE = 32 * 1024 * 1024
SAMPLE_PREFIX = b"PayableFix synthetic recovery check v1\n"


class CheckFailed(ValueError):
    """A closed failure. Never expose child output, input bytes or key material."""


def require(test):
    if not test:
        raise CheckFailed("Recovery check failed")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def _public(recipient):
    require(re.fullmatch(rb"age1pq1[a-z0-9]{1952}", recipient))
    return recipient.decode("ascii")


def _identity(value):
    lines = [s for s in value.splitlines() if s and not s.startswith(b"#")]
    require(
        len(lines) == 1 and re.fullmatch(rb"AGE-SECRET-KEY-PQ-1[A-Z0-9]{58}", lines[0])
    )
    return lines[0] + b"\n"


def _write_new(path, data):
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    require(path.read_bytes() == data)


def _fixture(root, expected):
    verify(root, expected)
    files = sorted(p for p in root.rglob("*") if p.is_file())
    require(sum(f.stat().st_size + 2048 for f in files) <= MAX_FIXTURE)
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w", format=tarfile.PAX_FORMAT) as archive:
        for file in files:
            info = tarfile.TarInfo(file.relative_to(root).as_posix())
            info.mode = 0o600
            info.size = file.stat().st_size
            with file.open("rb") as stream:
                archive.addfile(info, stream)
    verify(root, expected)
    require(data.tell() <= MAX_FIXTURE)
    return data.getvalue()


def check_sample(sample, receipt):
    require(receipt["kind"] == "synthetic-key-check-v1")
    require(len(sample) == len(SAMPLE_PREFIX) + 64 and sample.startswith(SAMPLE_PREFIX))
    require(sha(sample) == receipt["plaintext_sha256"])


class Age:
    """Call explicit age binaries with no shell and private input on stdin only."""

    def __init__(self, directory):
        self.directory = directory.resolve(strict=True)
        extension = ".exe" if os.name == "nt" else ""
        self.age = self.directory / ("age" + extension)
        self.keygen = self.directory / ("age-keygen" + extension)
        for tool in (self.age, self.keygen):
            require(tool.is_file() and not tool.is_symlink())
            require(self._run([tool, "--version"]).strip() == b"v1.4.0")

    @staticmethod
    def _run(command, data=b""):
        try:
            result = subprocess.run(
                command,
                input=data,
                capture_output=True,
                check=False,
                timeout=60,
                env={
                    k: os.environ[k]
                    for k in ("SystemRoot", "WINDIR", "TEMP", "TMP")
                    if k in os.environ
                },
            )
        except (OSError, subprocess.TimeoutExpired):
            raise CheckFailed("Encryption tool unavailable") from None
        # age may emit partial plaintext before detecting corruption. Check exit first.
        require(result.returncode == 0)
        return result.stdout

    def disposable(self):
        return _identity(self._run([self.keygen]))

    def recipient(self, identity):
        value = self._run([self.keygen, "-y"], _identity(identity)).strip()
        _public(value)
        return value

    def encrypt_sample(self, recipient, sample):
        require(0 < len(sample) <= MAX_FIXTURE)
        data = self._run([self.age, "-r", _public(recipient)], sample)
        require(data.startswith(b"age-encryption.org/v1\n"))
        return data

    def _decrypt(self, path, identity, digest):
        require(
            path.is_file()
            and not path.is_symlink()
            and path.stat().st_size <= MAX_FIXTURE + 65536
        )
        require(sha(path.read_bytes()) == digest)
        return self._run(
            [self.age, "-d", "-i", "-", path.resolve()], _identity(identity)
        )

    def seal(self, source, recipient, output, expected):
        require(not output.resolve().is_relative_to(source.resolve()))
        cipher = self.encrypt_sample(recipient, _fixture(source, expected))
        _write_new(output, cipher)
        return sha(cipher)

    def recover_fixture(self, path, identity, destination, source, expected, digest):
        """Compare to the independent fixture before writing any recovered file."""
        require(not destination.resolve().is_relative_to(source.resolve()))
        plain = self._decrypt(path, identity, digest)
        try:
            reference = _fixture(source, expected)
        except ValueError:
            raise CheckFailed("Unexpected fixture fingerprint") from None
        require(plain == reference)
        destination.mkdir(mode=0o700, exist_ok=False)
        with tarfile.open(fileobj=io.BytesIO(plain), mode="r:") as archive:
            for member in archive:
                require(member.isfile())
                target = destination / member.name
                require(target.resolve().is_relative_to(destination.resolve()))
                target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
                with archive.extractfile(member) as stream:
                    _write_new(target, stream.read())
        verify(destination, expected)

    def challenge(self, out, recipient):
        plain = SAMPLE_PREFIX + secrets.token_bytes(64)
        cipher = self.encrypt_sample(recipient, plain)
        _write_new(out, cipher)
        return {
            "kind": "synthetic-key-check-v1",
            "plaintext_sha256": sha(plain),
            "ciphertext_sha256": sha(cipher),
            "recipient_sha256": sha(recipient),
        }

    def confirm(self, path, identity, receipt):
        check_sample(
            self._decrypt(path, identity, receipt["ciphertext_sha256"]), receipt
        )
        require(sha(self.recipient(identity)) == receipt["recipient_sha256"])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    challenge = modes.add_parser("challenge")
    challenge.add_argument("--tools", type=Path, required=True)
    challenge.add_argument("--recipient-file", type=Path, required=True)
    challenge.add_argument("--output", type=Path, required=True)
    compare = modes.add_parser("compare")
    compare.add_argument("--recovered", type=Path, required=True)
    compare.add_argument("--encrypted", type=Path, required=True)
    for mode in (challenge, compare):
        mode.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.mode == "challenge":
            require(not args.receipt.exists() and not args.output.exists())
            require(args.output.resolve() != args.receipt.resolve())
            require(args.recipient_file.stat().st_size < 4096)
            recipient = args.recipient_file.read_bytes().strip()
            record = Age(args.tools).challenge(args.output, recipient)
            _write_new(args.receipt, json.dumps(record, indent=2).encode("ascii"))
            print("Synthetic challenge created. Keep the receipt independently.")
        else:
            require(
                args.recovered.stat().st_size < 4096
                and args.receipt.stat().st_size < 4096
            )
            require(args.encrypted.stat().st_size < 65536)
            receipt = json.loads(args.receipt.read_text(encoding="ascii"))
            require(sha(args.encrypted.read_bytes()) == receipt["ciphertext_sha256"])
            check_sample(args.recovered.read_bytes(), receipt)
            print(
                "Synthetic sample matches. Confirm independent key custody separately."
            )
    except (ValueError, OSError, TypeError, KeyError):
        print("Recovery check failed. Preserve the existing files.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
