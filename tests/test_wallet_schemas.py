from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.models.wallet import WalletHistoryFilter, WalletTransactionType
from app.schemas.wallet import WalletTransactionCreate


def test_wallet_request_accepts_deposit() -> None:
    request = WalletTransactionCreate(type=WalletTransactionType.deposit, amount="125.50")
    assert request.amount == Decimal("125.50")


@pytest.mark.parametrize("transaction_type", [WalletTransactionType.bonus, WalletTransactionType.admin_credit])
def test_wallet_request_rejects_privileged_transaction_types(
    transaction_type: WalletTransactionType,
) -> None:
    with pytest.raises(ValidationError):
        WalletTransactionCreate(type=transaction_type, amount="10.00")


def test_wallet_request_rejects_more_than_two_decimal_places() -> None:
    with pytest.raises(ValidationError):
        WalletTransactionCreate(type=WalletTransactionType.deposit, amount="1.001")


def test_history_filter_exposes_supported_categories() -> None:
    assert WalletHistoryFilter.game.value == "game"
    assert WalletHistoryFilter.admin.value == "admin"
