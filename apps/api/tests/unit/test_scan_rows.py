"""Recover printed numeric cells without inventing digits or rates."""

import pytest

from ap_invoice.extraction.scan_rows import recover_separators


@pytest.mark.parametrize(
    "tail",
    [
        "2 100.00 | 200.00 | 18%",
        "2 | 100.00 200.00 | 18%",
        "2 | 100.00 | 200.00 18%",
    ],
)
def test_partial_numeric_columns(tail):
    assert (
        recover_separators(f"A-1 | Widget 12 | {tail}")
        == "A-1 | Widget 12 | 2 | 100.00 | 200.00 | 18%"
    )


@pytest.mark.parametrize(
    "row",
    [
        "A | Box | 1 100.00 | 250.00 | 18%",
        "A | Box | 1.23 | 4.56 | 18%",
        "A | Box | 2 | 100.00 | 200.00 | 18%",
        "A | Box | 2 | 100.00 | 200.00",
        "A | Box | 2 | 100.00 200.00 18%",
        "A | Box | 2 | 100.00 200.00 | -18%",
        "A | Box | 2 | 100.00 200.00 | 180%",
    ],
)
def test_ambiguous_rows_are_unchanged(row):
    assert recover_separators(row) == row
