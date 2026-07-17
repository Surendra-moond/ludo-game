from decimal import Decimal
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.wallet import (
    RazorpayWebhookEvent,
    UserWallet,
    WalletTransaction,
    WalletTransactionStatus,
    WalletTransactionType,
)
from app.core.config import get_settings
from app.payments.orders import (
    PaymentOrder,
    PaymentOrderProvider,
    RazorpayPaymentGateway,
    verify_payment_signature,
)
from app.repositories.wallet_repository import WalletRepository
from app.schemas.wallet import DepositOrderCreate, RazorpayPaymentVerification, WalletTransactionCreate

ZERO = Decimal("0.00")


class WalletService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.wallets = WalletRepository(session)

    async def get_wallet(self, user: User) -> UserWallet:
        wallet = await self.wallets.get_or_create_wallet(user.id)
        await self.session.commit()
        await self.session.refresh(wallet)
        return wallet

    async def create_player_transaction(
        self, user: User, payload: WalletTransactionCreate
    ) -> WalletTransaction:
        transaction_id = payload.transaction_id
        try:
            if transaction_id:
                existing = await self.wallets.get_transaction(transaction_id)
                if existing:
                    if existing.user_id != user.id:
                        raise HTTPException(
                            status_code=status.HTTP_409_CONFLICT,
                            detail="Transaction ID is already in use",
                        )
                    return existing
            wallet = await self.wallets.get_or_create_wallet(user.id, for_update=True)
            transaction = WalletTransaction(
                transaction_id=transaction_id,
                user_id=user.id,
                type=payload.type,
                amount=payload.amount,
                status=WalletTransactionStatus.pending,
                description=payload.description,
            )
            if payload.type == WalletTransactionType.withdraw:
                if wallet.balance - wallet.locked_balance < payload.amount:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Insufficient available balance",
                    )
                wallet.locked_balance += payload.amount
            await self.wallets.add_transaction(transaction)
            await self.session.commit()
        except IntegrityError as error:
            await self.session.rollback()
            if transaction_id:
                existing = await self.wallets.get_transaction(transaction_id)
                if existing and existing.user_id == user.id:
                    return existing
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Transaction ID is already in use"
            ) from error
        await self.session.refresh(transaction)
        return transaction

    async def create_deposit_order(
        self,
        user: User,
        payload: DepositOrderCreate,
        provider: PaymentOrderProvider | None = None,
    ) -> tuple[WalletTransaction, PaymentOrder]:
        minimum_amount = get_settings().minimum_deposit_amount
        if payload.amount < minimum_amount:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Minimum deposit amount is {minimum_amount}",
            )

        if payload.transaction_id:
            existing = await self.wallets.get_transaction(payload.transaction_id)
            if existing:
                if (
                    existing.user_id != user.id
                    or existing.type != WalletTransactionType.deposit
                    or existing.amount != payload.amount
                ):
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Transaction ID is already in use for a different transaction",
                    )
                if existing.razorpay_order_id:
                    return existing, PaymentOrder(
                        order_id=existing.razorpay_order_id,
                        provider="razorpay",
                        amount=existing.amount,
                        currency="INR",
                        status="created",
                    )
                transaction = existing
            else:
                transaction = await self.create_player_transaction(
                    user,
                    WalletTransactionCreate(
                        transaction_id=payload.transaction_id,
                        type=WalletTransactionType.deposit,
                        amount=payload.amount,
                        description="Razorpay deposit order",
                    ),
                )
        else:
            transaction = await self.create_player_transaction(
                user,
                WalletTransactionCreate(
                    type=WalletTransactionType.deposit,
                    amount=payload.amount,
                    description="Razorpay deposit order",
                ),
            )

        try:
            gateway = provider or RazorpayPaymentGateway(get_settings())
        except RuntimeError as error:
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(error)) from error
        try:
            payment_order = await gateway.create_order(
                receipt=transaction.transaction_id, amount=transaction.amount
            )
        except RuntimeError as error:
            raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(error)) from error
        transaction.razorpay_order_id = payment_order.order_id
        await self.session.commit()
        await self.session.refresh(transaction)
        return transaction, payment_order

    async def verify_razorpay_payment(
        self, user: User, payload: RazorpayPaymentVerification
    ) -> tuple[WalletTransaction, bool]:
        settings = get_settings()
        if not settings.razorpay_key_secret:
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Payments unavailable")
        transaction = await self.wallets.get_by_razorpay_order_id(payload.razorpay_order_id)
        if not transaction or transaction.user_id != user.id or transaction.type != WalletTransactionType.deposit:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Deposit order not found")
        if not verify_payment_signature(
            order_id=transaction.razorpay_order_id or "",
            payment_id=payload.razorpay_payment_id,
            signature=payload.razorpay_signature,
            secret=settings.razorpay_key_secret.get_secret_value(),
        ):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid Razorpay signature")
        if transaction.razorpay_payment_id and transaction.razorpay_payment_id != payload.razorpay_payment_id:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Deposit already has a payment")
        transaction.razorpay_payment_id = payload.razorpay_payment_id
        transaction.razorpay_signature = payload.razorpay_signature
        try:
            await self.session.commit()
        except IntegrityError as error:
            await self.session.rollback()
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Payment ID is already in use") from error
        await self.session.refresh(transaction)
        return transaction, transaction.status == WalletTransactionStatus.success

    async def process_razorpay_webhook(
        self, *, event_id: str, event_type: str, payment: dict[str, object]
    ) -> bool:
        if await self.wallets.get_webhook_event(event_id):
            return True
        order_id = payment.get("order_id")
        payment_id = payment.get("id")
        if not isinstance(order_id, str) or not isinstance(payment_id, str):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid Razorpay payment payload")
        event = RazorpayWebhookEvent(event_id=event_id, event_type=event_type, razorpay_order_id=order_id)
        try:
            await self.wallets.add_webhook_event(event)
            transaction = await self.wallets.get_by_razorpay_order_id(order_id)
            if not transaction or transaction.type != WalletTransactionType.deposit:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Deposit order not found")
            amount = payment.get("amount")
            if not isinstance(amount, int) or Decimal(amount) != transaction.amount * 100:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Payment amount mismatch")
            if transaction.razorpay_payment_id and transaction.razorpay_payment_id != payment_id:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Unexpected payment ID")
            transaction.razorpay_payment_id = payment_id
            if event_type == "payment.captured" and transaction.status != WalletTransactionStatus.success:
                wallet = await self.wallets.get_or_create_wallet(transaction.user_id, for_update=True)
                self._apply_success(wallet, WalletTransactionType.deposit, transaction.amount)
                transaction.status = WalletTransactionStatus.success
            elif event_type == "payment.failed" and transaction.status == WalletTransactionStatus.pending:
                transaction.status = WalletTransactionStatus.failed
            await self.session.commit()
        except IntegrityError as error:
            await self.session.rollback()
            if await self.wallets.get_webhook_event(event_id):
                return True
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Conflicting Razorpay webhook"
            ) from error
        return False

    async def cancel_player_transaction(self, user: User, transaction_id: UUID) -> WalletTransaction:
        transaction = await self.wallets.get_user_transaction(user.id, transaction_id)
        if not transaction:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")
        if transaction.status != WalletTransactionStatus.pending:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Only pending transactions can be cancelled",
            )
        if transaction.type == WalletTransactionType.withdraw:
            wallet = await self.wallets.get_or_create_wallet(user.id, for_update=True)
            wallet.locked_balance = max(ZERO, wallet.locked_balance - transaction.amount)
        transaction.status = WalletTransactionStatus.cancelled
        await self.session.commit()
        await self.session.refresh(transaction)
        return transaction

    async def record_successful_transaction(
        self,
        user_id: UUID,
        transaction_type: WalletTransactionType,
        amount: Decimal,
        description: str = "",
        transaction_id: UUID | None = None,
    ) -> WalletTransaction:
        """Internal game/admin operation; call after its domain action is authorized."""
        if amount <= ZERO:
            raise ValueError("amount must be greater than zero")
        if transaction_id:
            existing = await self.wallets.get_transaction(transaction_id)
            if existing:
                return existing
        wallet = await self.wallets.get_or_create_wallet(user_id, for_update=True)
        transaction = WalletTransaction(
            transaction_id=transaction_id,
            user_id=user_id,
            type=transaction_type,
            amount=amount,
            status=WalletTransactionStatus.success,
            description=description.strip(),
        )
        self._apply_success(wallet, transaction_type, amount)
        await self.wallets.add_transaction(transaction)
        await self.session.commit()
        await self.session.refresh(transaction)
        return transaction

    async def settle_pending_transaction(
        self, transaction_id: UUID, final_status: WalletTransactionStatus
    ) -> WalletTransaction:
        """Finalize a non-Razorpay pending transaction from an authorized internal workflow."""
        if final_status not in {
            WalletTransactionStatus.success,
            WalletTransactionStatus.failed,
            WalletTransactionStatus.cancelled,
        }:
            raise ValueError("a pending transaction must be settled to success, failed, or cancelled")
        transaction = await self.wallets.get_transaction(transaction_id)
        if not transaction:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")
        if transaction.status != WalletTransactionStatus.pending:
            if transaction.status == final_status:
                return transaction
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Transaction has already been finalized",
            )
        wallet = await self.wallets.get_or_create_wallet(transaction.user_id, for_update=True)
        if final_status == WalletTransactionStatus.success:
            self._apply_success(wallet, transaction.type, transaction.amount)
        elif transaction.type == WalletTransactionType.withdraw:
            wallet.locked_balance = max(ZERO, wallet.locked_balance - transaction.amount)
        transaction.status = final_status
        await self.session.commit()
        await self.session.refresh(transaction)
        return transaction

    @staticmethod
    def _apply_success(
        wallet: UserWallet, transaction_type: WalletTransactionType, amount: Decimal
    ) -> None:
        if transaction_type in {
            WalletTransactionType.deposit,
            WalletTransactionType.refund,
            WalletTransactionType.admin_credit,
        }:
            wallet.balance += amount
        elif transaction_type == WalletTransactionType.winning:
            wallet.balance += amount
            wallet.winning_balance += amount
        elif transaction_type == WalletTransactionType.bonus:
            wallet.balance += amount
            wallet.bonus_balance += amount
        elif transaction_type == WalletTransactionType.withdraw:
            if wallet.locked_balance < amount:
                raise HTTPException(status_code=409, detail="Withdrawal is not locked")
            wallet.balance -= amount
            wallet.locked_balance -= amount
        elif transaction_type in {WalletTransactionType.game_entry, WalletTransactionType.admin_debit}:
            if wallet.balance - wallet.locked_balance < amount:
                raise HTTPException(status_code=409, detail="Insufficient available balance")
            bonus_used = min(wallet.bonus_balance, amount)
            wallet.bonus_balance -= bonus_used
            remaining = amount - bonus_used
            winning_used = min(wallet.winning_balance, remaining)
            wallet.winning_balance -= winning_used
            wallet.balance -= amount
