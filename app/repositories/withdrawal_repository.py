from uuid import UUID
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.withdrawal import WithdrawalPolicy, WithdrawalRequest, WithdrawalStatus


class WithdrawalRepository:
    def __init__(self, session: AsyncSession) -> None: self.session = session
    async def policy(self) -> WithdrawalPolicy:
        policy = await self.session.get(WithdrawalPolicy, 1)
        if not policy:
            from decimal import Decimal
            policy = WithdrawalPolicy(id=1, maximum_amount=Decimal("50000.00"))
            self.session.add(policy); await self.session.flush()
        return policy
    async def get(self, request_id: UUID) -> WithdrawalRequest | None: return await self.session.get(WithdrawalRequest, request_id)
    async def list(self, user_id: UUID | None, page: int, size: int, state: WithdrawalStatus | None) -> tuple[list[WithdrawalRequest], int]:
        filters = [] if user_id is None else [WithdrawalRequest.user_id == user_id]
        if state: filters.append(WithdrawalRequest.status == state)
        stmt = select(WithdrawalRequest).where(*filters).order_by(WithdrawalRequest.created_at.desc())
        total = await self.session.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        items = (await self.session.scalars(stmt.offset((page-1)*size).limit(size))).all()
        return list(items), total
