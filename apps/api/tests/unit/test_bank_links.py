import pytest

from ap_invoice.domain.accounting import review, sample


def bank(lines):
    data = sample()
    data["deposits"] = data["deposits"].splitlines()[0] + "\n" + lines
    return review("2026-12-21", data)["settlements"][0]


def test_partial_batch_keeps_unassigned_amount():
    row = bank("X,P1,PKR,90000\nY,P1,PKR,3000\nZ,P1,PKR,10")
    assert row["Status"] == "Hold" and row["Candidate links"] == "X + Y"
    assert row["Unlinked"] == "Z" and row["Residual"] == "-10.00"


def test_ambiguous_paths_withhold_proposals():
    row = bank("X,P1,PKR,93000\nY,P1,PKR,3000\nZ,P1,PKR,90000")
    assert row["Candidate links"] == "—" and row["Reason"] == "Ambiguous combinations"


@pytest.mark.parametrize(
    "order", ["X,P1,PKR,90000\nY,P1,PKR,3000", "Y,P1,PKR,3000\nX,P1,PKR,90000"]
)
def test_assignment_deterministic(order):
    assert bank(order)["Candidate links"] == "X + Y"
