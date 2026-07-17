from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.wallet import WalletHistoryFilter, WalletTransactionStatus, WalletTransactionType


class WalletResponse(BaseModel):
    """Authenticated player's wallet summary for the wallet home screen."""

    current_balance: Decimal
    winning_balance: Decimal
    bonus_balance: Decimal
    recent_transactions: list["WalletTransactionResponse"]


class WalletTransactionCreate(BaseModel):
    """Legacy player endpoint; only deposits may be created here."""

    transaction_id: UUID | None = None
    type: WalletTransactionType
    amount: Decimal = Field(gt=0, max_digits=18, decimal_places=2)
    description: str = Field(default="", max_length=500)

    @field_validator("type")
    @classmethod
    def validate_player_type(cls, value: WalletTransactionType) -> WalletTransactionType:
        if value != WalletTransactionType.deposit:
            raise ValueError("use the withdrawal request API for withdrawals")
        return value

    @field_validator("description")
    @classmethod
    def strip_description(cls, value: str) -> str:
        return value.strip()


class DepositOrderCreate(BaseModel):
    """Request a gateway-neutral order for adding money to the wallet."""

    transaction_id: UUID | None = Field(
        default=None,
        description="Optional client idempotency key; reuse it only for the same deposit.",
    )
    amount: Decimal = Field(gt=0, max_digits=18, decimal_places=2)


class PaymentOrderResponse(BaseModel):
    order_id: str
    provider: str
    amount: Decimal
    currency: str
    status: str
    checkout_url: str | None = None


class WalletTransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    transaction_id: UUID
    user_id: UUID
    type: WalletTransactionType
    amount: Decimal
    status: WalletTransactionStatus
    description: str
    created_at: datetime


class WalletTransactionPage(BaseModel):
    items: list[WalletTransactionResponse]
    total: int
    page: int
    page_size: int


class DepositOrderResponse(BaseModel):
    transaction: WalletTransactionResponse
    payment_order: PaymentOrderResponse


class RazorpayPaymentVerification(BaseModel):
    razorpay_order_id: str = Field(min_length=1, max_length=64)
    razorpay_payment_id: str = Field(min_length=1, max_length=64)
    razorpay_signature: str = Field(min_length=64, max_length=128, pattern=r"^[a-fA-F0-9]+$")


class PaymentVerificationResponse(BaseModel):
    transaction: WalletTransactionResponse
    verified: bool
    credited: bool


class RazorpayWebhookResponse(BaseModel):
    accepted: bool = True
    duplicate: bool = False
