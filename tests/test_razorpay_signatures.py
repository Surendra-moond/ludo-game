import hashlib
import hmac

from app.payments.orders import verify_payment_signature, verify_webhook_signature


def test_verifies_razorpay_checkout_signature() -> None:
    secret = "checkout-secret"
    signature = hmac.new(secret.encode(), b"order_123|pay_123", hashlib.sha256).hexdigest()
    assert verify_payment_signature(
        order_id="order_123", payment_id="pay_123", signature=signature, secret=secret
    )


def test_verifies_raw_webhook_signature() -> None:
    secret = "webhook-secret"
    body = b'{"event":"payment.captured"}'
    signature = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    assert verify_webhook_signature(raw_body=body, signature=signature, secret=secret)
    assert not verify_webhook_signature(raw_body=body, signature="invalid", secret=secret)
