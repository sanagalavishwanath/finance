from decimal import Decimal

import pytest
from pydantic import ValidationError

from ledgerlens.models import Transaction


def test_valid_transaction():
    t = Transaction(
        date="2026-10-28",
        description="UPI-NETFLIX-NETFLIX@okaxis",
        amount="649.00",
        direction="out",
        reference="0000412345678901",
    )
    assert t.amount == Decimal("649.00")
    assert t.direction == "out"


def test_bad_direction_rejected():
    with pytest.raises(ValidationError):
        Transaction(
            date="2026-10-28",
            description="UPI-NETFLIX-NETFLIX@okaxis",
            amount="649.00",
            direction="sideways",
        )


def test_reference_is_optional():
    t = Transaction(
        date="2026-10-28",
        description="ATM WDL MUMBAI",
        amount="500.00",
        direction="out",
    )
    assert t.reference is None