from decimal import Decimal
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.models.wallet import WalletTransaction, WalletTransactionStatus, WalletTransactionType
from app.models.withdrawal import WithdrawalRequest, WithdrawalStatus
from app.repositories.wallet_repository import WalletRepository
from app.repositories.withdrawal_repository import WithdrawalRepository

class WithdrawalService:
    def __init__(self, session: AsyncSession) -> None: self.session=session; self.wallets=WalletRepository(session); self.requests=WithdrawalRepository(session)
    async def create(self, user: User, amount: Decimal) -> WithdrawalRequest:
        policy = await self.requests.policy(); wallet = await self.wallets.get_or_create_wallet(user.id, for_update=True)
        if amount > policy.maximum_amount: raise HTTPException(422, f"Maximum withdrawal amount is {policy.maximum_amount}")
        if wallet.winning_balance - wallet.locked_balance < amount: raise HTTPException(409, "Insufficient available winning balance")
        tx = WalletTransaction(user_id=user.id, type=WalletTransactionType.withdraw, amount=amount, status=WalletTransactionStatus.pending, description="Withdrawal request")
        self.session.add(tx); await self.session.flush(); wallet.locked_balance += amount
        request = WithdrawalRequest(user_id=user.id, wallet_transaction_id=tx.id, amount=amount)
        self.session.add(request); await self.session.commit(); await self.session.refresh(request); return request
    async def transition(self, request_id: UUID, target: WithdrawalStatus, admin: User, reason: str | None = None) -> WithdrawalRequest:
        request = await self.requests.get(request_id)
        if not request: raise HTTPException(404, "Withdrawal request not found")
        allowed = {WithdrawalStatus.pending:{WithdrawalStatus.approved,WithdrawalStatus.rejected}, WithdrawalStatus.approved:{WithdrawalStatus.processing,WithdrawalStatus.failed}, WithdrawalStatus.processing:{WithdrawalStatus.completed,WithdrawalStatus.failed}}
        if target not in allowed.get(request.status, set()): raise HTTPException(409, "Invalid withdrawal status transition")
        tx = await self.session.get(WalletTransaction, request.wallet_transaction_id); wallet = await self.wallets.get_or_create_wallet(request.user_id, for_update=True)
        if target in {WithdrawalStatus.rejected, WithdrawalStatus.failed}: wallet.locked_balance -= request.amount; tx.status=WalletTransactionStatus.failed
        elif target == WithdrawalStatus.completed:
            if wallet.winning_balance < request.amount: raise HTTPException(409, "Winning balance no longer available")
            wallet.balance -= request.amount; wallet.winning_balance -= request.amount; wallet.locked_balance -= request.amount; tx.status=WalletTransactionStatus.success
        request.status=target; request.reviewed_by=admin.id; request.reason=reason
        await self.session.commit(); await self.session.refresh(request); return request
