"""Optional, bounded Tesseract verification of uncertain printed product codes."""

import csv
import io
import re
import subprocess
from collections.abc import Callable
from itertools import groupby
from pathlib import Path
from typing import Any

from PIL import Image

from ap_invoice.extraction.scan_grid import valid_cells

type Reading = tuple[str, float] | None
_CODE = re.compile(r"[A-Za-z0-9][A-Za-z0-9.-]{1,39}")


def read_code(image: Image.Image) -> Reading:
    """Read a single cell in memory. A failed optional read cannot replace text."""
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    try:
        proc = subprocess.run(
            ["tesseract", "stdin", "stdout", "--psm", "7", "tsv"],
            input=buf.getvalue(),
            capture_output=True,
            check=True,
            timeout=2,
        )
        stream = io.StringIO(proc.stdout.decode("utf8"))
        words = [r for r in csv.DictReader(stream, delimiter="\t") if r.get("level") == "5"]
        if len(words) != 1:
            return None
        return words[0]["text"].strip(), float(words[0]["conf"]) / 100
    except (
        OSError,
        subprocess.SubprocessError,
        ValueError,
        TypeError,
        KeyError,
        csv.Error,
        AttributeError,
    ):
        return None


def confirm_skus(
    path: Path,
    words: list[dict[str, Any]],
    read: Callable[[Image.Image], Reading],
    budget: int = 16,
) -> int:
    """Require the two crop scales to agree. All such lines stay on review."""
    for _, items in groupby(words, key=lambda w: w.get("source_row")):
        row = list(items)
        first = row[0]
        original = first["text"]
        if (
            len(row) < 11
            or first["score"] >= 0.8
            or not _CODE.fullmatch(original)
            or row[1]["text"] != "|"
        ):
            continue
        cells = [v.strip() for v in " ".join(item["text"] for item in row).split("|")]
        if len(cells) != 6 or not valid_cells(cells):
            continue
        l, t, r, b = (int(first[k]) for k in ("x0", "y0", "x1", "y1"))
        if not (6 <= r - l <= 800 and 8 <= b - t <= 120 and l >= 8 and t >= 7):
            continue
        if first["score"] < 0.70:
            first["cell_read"] = True
        if budget < 2:
            continue
        with Image.open(path) as page:
            if (
                page.width * page.height > 24_000_000
                or r + 6 > min(page.width, row[1]["x0"])
                or b + 7 > page.height
            ):
                continue
            crop = page.crop((l - 8, t - 7, r + 6, b + 7))
        budget -= 1
        a = read(crop)
        if not a or a[0] == original or not _CODE.fullmatch(a[0]) or len(a[0]) != len(original):
            continue
        if sum(x != y for x, y in zip(a[0], original, strict=True)) != 1:
            continue
        budget -= 1
        second = read(crop.resize((int(crop.width * 1.5), int(crop.height * 1.5))))
        if (
            second
            and second[0] == a[0]
            and all(0.75 <= s <= 1 and s > first["score"] for s in (a[1], second[1]))
        ):
            first.update(text=a[0], cell_read=True)
    return budget
