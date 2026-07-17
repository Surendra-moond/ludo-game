from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.kyc import KYCRequest, KYCStatus


class KYCRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, kyc_id: UUID) -> KYCRequest | None:
        return await self.session.get(KYCRequest, kyc_id)

    async def get_by_user(self, user_id: UUID) -> KYCRequest | None:
        return await self.session.scalar(
            select(KYCRequest).where(KYCRequest.user_id == user_id)
        )

    async def list(
        self,
        page: int,
        page_size: int,
        status_filter: KYCStatus | None = None,
    ) -> tuple[list[KYCRequest], int]:
        stmt = select(KYCRequest).order_by(KYCRequest.created_at.desc())
        if status_filter:
            stmt = stmt.where(KYCRequest.status == status_filter)
        total = await self.session.scalar(
            select(func.count()).select_from(stmt.subquery())
        ) or 0
        items = list(
            (
                await self.session.scalars(
                    stmt.offset((page - 1) * page_size).limit(page_size)
                )
            ).all()
        )
        return items, total

    async def count_pending(self) -> int:
        return await self.session.scalar(
            select(func.count(KYCRequest.id)).where(KYCRequest.status == KYCStatus.pending)
        ) or 0

    async def add(self, kyc: KYCRequest) -> KYCRequest:
        self.session.add(kyc)
        await self.session.flush()
        await self.session.refresh(kyc)
        return kyc
