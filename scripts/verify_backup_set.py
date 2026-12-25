"""Offline copy integrity only. Never connects, exports, extracts or writes.

Run on a closed, trusted, encrypted directory. Keep its original fingerprint
separately. A match cannot prove source completeness or successful recovery.
"""

import argparse
import hashlib
import json
import re
import stat
import sys
from pathlib import Path
from uuid import UUID


def _require(valid: bool) -> None:
    if not valid:
        raise ValueError("Invalid backup set")


def _inspect(path: Path, *, directory: bool) -> None:
    info = path.lstat()
    if hasattr(info, "st_file_attributes"):
        _require(not (info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT))
    if directory:
        _require(stat.S_ISDIR(info.st_mode))
    else:
        _require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size > 0)


def _children(directory: Path) -> list[Path]:
    _inspect(directory, directory=True)
    children = sorted(directory.iterdir(), key=lambda p: p.name)
    _require(bool(children))
    return children


def _digest(path: Path, *, archive: bool = False) -> str:
    _inspect(path, directory=False)
    with path.open("rb") as stream:
        if archive:
            _require(stream.read(5) == b"PGDMP" and bool(stream.read(1)))
            stream.seek(0)
        return hashlib.file_digest(stream, "sha256").hexdigest()


def fingerprint(root: Path) -> str:
    """Bind every file's relative key and content to a portable SHA-256 digest."""
    _require(
        [p.name for p in _children(root)]
        == ["database.dump", "identities.export", "originals"]
    )
    records = [
        ("database.dump", _digest(root / "database.dump", archive=True)),
        ("identities.export", _digest(root / "identities.export")),
    ]
    for tenant in _children(root / "originals"):
        _require(str(UUID(tenant.name)) == tenant.name)
        for invoice in _children(tenant):
            _require(str(UUID(invoice.name)) == invoice.name)
            for obj in _children(invoice):
                _require(
                    re.fullmatch(r"[0-9a-f]{64}\.(pdf|png|jpe?g|txt)", obj.name)
                    is not None
                )
                digest = _digest(obj)
                _require(digest == obj.stem)
                records.append((obj.relative_to(root).as_posix(), digest))
    contents = json.dumps(records, separators=(",", ":")).encode("ascii")
    return hashlib.sha256(contents).hexdigest()


def verify(root: Path, expected: str) -> None:
    _require(re.fullmatch("[0-9a-f]{64}", expected) is not None)
    _require(fingerprint(root) == expected)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--fingerprint", action="store_true")
    mode.add_argument("--expected")
    args = parser.parse_args(argv)
    try:
        if args.fingerprint:
            print(fingerprint(args.directory))
        else:
            verify(args.directory, args.expected)
            print(
                "Copy integrity matches. Source completeness and restore still require verification."
            )
    except (OSError, ValueError):
        print(
            "Backup check failed. Keep the source protected and investigate offline.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
