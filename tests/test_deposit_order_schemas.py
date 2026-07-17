from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas.wallet import DepositOrderCreate


def test_deposit_order_accepts_a_two_decimal_amount() -> None:
    order = DepositOrderCreate(amount="10.50")
    assert order.amount == Decimal("10.50")


@pytest.mark.parametrize("amount", ["0", "-1", "1.001"])
def test_deposit_order_rejects_invalid_amounts(amount: str) -> None:
    with pytest.raises(ValidationError):
        DepositOrderCreate(amount=amount)
