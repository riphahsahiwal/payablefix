"""Disposable generations with age. No input datasets, credentials or remote access."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID

from backup_encryption import Age, CheckFailed, require, sha
from verify_backup_set import fingerprint


def rehearse(tools):
    identity = tools.disposable()
    recipient = tools.recipient(identity)
    with TemporaryDirectory(prefix="pf-synthetic-") as temp:
        root = Path(temp)
        slots = {}
        # End the simulated month on Sunday. Promote only a completed week
        # strictly before the final seven daily generations.
        daily_start = 35 - 7 + 1
        for day in range(1, 36):
            source = root / f"generation-{day}"
            objects = source / "originals" / str(UUID(int=1)) / str(UUID(int=day))
            objects.mkdir(parents=True)
            content = f"synthetic invoice {day}".encode()
            (objects / (sha(content) + ".txt")).write_bytes(content)
            (source / "database.dump").write_bytes(b"PGDMPfixture" + content)
            (source / "identities.export").write_bytes(b"fixture identity " + content)
            expected = fingerprint(source)
            for group, index in [("daily", day % 7)] + (
                [("weekly", (day // 7) % 4)]
                if day < daily_start and day % 7 == 0
                else []
            ):
                path = root / f"{group}-{day}.age"
                digest = tools.seal(source, recipient, path, expected)
                slots[group, index] = (day, path, source, expected, digest)
        require(
            sorted(v[0] for k, v in slots.items() if k[0] == "daily")
            == list(range(29, 36))
        )
        require(
            sorted(v[0] for k, v in slots.items() if k[0] == "weekly")
            == [7, 14, 21, 28]
        )
        require(len({slot[0] for slot in slots.values()}) == 11)
        for (group, index), (_, path, source, expected, digest) in slots.items():
            tools.recover_fixture(
                path,
                identity,
                root / f"restore-{group}-{index}",
                source,
                expected,
                digest,
            )
        _, latest, source, expected, digest = slots["daily", 0]
        damaged = root / "damaged.age"
        damaged.write_bytes(latest.read_bytes()[:-1])
        try:
            tools.recover_fixture(
                damaged, identity, root / "unsafe", source, expected, digest
            )
        except CheckFailed:
            require(not (root / "unsafe").exists())
        else:
            raise CheckFailed("Damaged copy accepted")
        _, prior, source, expected, digest = slots["daily", 6]
        tools.recover_fixture(
            prior, identity, root / "rollback", source, expected, digest
        )
    return {
        "synthetic": True,
        "daily": 7,
        "weekly": 4,
        "recovered": len(slots),
        "rollback_verified": True,
        "live_ready": False,
    }


if __name__ == "__main__":
    print(json.dumps(rehearse(Age(Path(os.environ["PAYABLEFIX_AGE_DIR"])))))
