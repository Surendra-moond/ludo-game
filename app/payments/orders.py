import hashlib
import hmac
from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol
from uuid import UUID

import httpx

from app.core.config import Settings


@dataclass(frozen=True, slots=True)
class PaymentOrder:
    order_id: str
    provider: str
    amount: Decimal
    currency: str
    status: str
    checkout_url: str | None = None


class PaymentOrderProvider(Protocol):
    async def create_order(self, *, receipt: UUID, amount: Decimal) -> PaymentOrder: ...


class RazorpayPaymentGateway:
    """Small async adapter around Razorpay's Orders API."""

    def __init__(self, settings: Settings) -> None:
        if not settings.razorpay_key_id or not settings.razorpay_key_secret:
            raise RuntimeError("Razorpay credentials are not configured")
        self.key_id = settings.razorpay_key_id
        self.key_secret = settings.razorpay_key_secret.get_secret_value()

    async def create_order(self, *, receipt: UUID, amount: Decimal) -> PaymentOrder:
        payload = {
            "amount": int(amount * 100),
            "currency": "INR",
            "receipt": str(receipt),
            "notes": {"wallet_transaction_id": str(receipt)},
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    "https://api.razorpay.com/v1/orders",
                    auth=(self.key_id, self.key_secret),
                    json=payload,
                )
                response.raise_for_status()
        except httpx.HTTPError as error:
            raise RuntimeError("Razorpay order creation failed") from error
        data = response.json()
        return PaymentOrder(
            order_id=data["id"],
            provider="razorpay",
            amount=Decimal(data["amount"]) / 100,
            currency=data["currency"],
            status=data["status"],
        )


def verify_payment_signature(*, order_id: str, payment_id: str, signature: str, secret: str) -> bool:
    message = f"{order_id}|{payment_id}".encode()
    expected = hmac.new(secret.encode(), message, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


def verify_webhook_signature(*, raw_body: bytes, signature: str, secret: str) -> bool:
    expected = hmac.new(secret.encode(), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)
