from uuid import UUID

from sqlalchemy import String, cast, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.wallet import (
    UserWallet,
    WalletHistoryFilter,
    RazorpayWebhookEvent,
    WalletTransaction,
    WalletTransactionStatus,
    WalletTransactionType,
)


class WalletRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_wallet(self, user_id: UUID, *, for_update: bool = False) -> UserWallet | None:
        statement = select(UserWallet).where(UserWallet.user_id == user_id)
        if for_update:
            statement = statement.with_for_update()
        return await self.session.scalar(statement)

    async def get_or_create_wallet(self, user_id: UUID, *, for_update: bool = False) -> UserWallet:
        wallet = await self.get_wallet(user_id, for_update=for_update)
        if wallet:
            return wallet
        wallet = UserWallet(user_id=user_id)
        self.session.add(wallet)
        await self.session.flush()
        return wallet

    async def get_transaction(self, transaction_id: UUID) -> WalletTransaction | None:
        return await self.session.scalar(
            select(WalletTransaction).where(WalletTransaction.transaction_id == transaction_id)
        )

    async def get_by_razorpay_order_id(self, order_id: str) -> WalletTransaction | None:
        return await self.session.scalar(
            select(WalletTransaction).where(WalletTransaction.razorpay_order_id == order_id)
        )

    async def get_webhook_event(self, event_id: str) -> RazorpayWebhookEvent | None:
        return await self.session.scalar(
            select(RazorpayWebhookEvent).where(RazorpayWebhookEvent.event_id == event_id)
        )

    async def add_webhook_event(self, event: RazorpayWebhookEvent) -> RazorpayWebhookEvent:
        self.session.add(event)
        await self.session.flush()
        return event

    async def get_user_transaction(self, user_id: UUID, transaction_id: UUID) -> WalletTransaction | None:
        return await self.session.scalar(
            select(WalletTransaction).where(
                WalletTransaction.user_id == user_id,
                WalletTransaction.transaction_id == transaction_id,
            )
        )

    async def add_transaction(self, transaction: WalletTransaction) -> WalletTransaction:
        self.session.add(transaction)
        await self.session.flush()
        return transaction

    async def list_transactions(
        self,
        user_id: UUID,
        page: int,
        page_size: int,
        status: WalletTransactionStatus | None = None,
        search: str | None = None,
        category: WalletHistoryFilter | None = None,
    ) -> tuple[list[WalletTransaction], int]:
        filters = [WalletTransaction.user_id == user_id]
        if status:
            filters.append(WalletTransaction.status == status)
        if category:
            filters.append(WalletTransaction.type.in_(self._category_types(category)))
        if search:
            normalized_search = f"%{search.strip()}%"
            filters.append(
                or_(
                    WalletTransaction.description.ilike(normalized_search),
                    cast(WalletTransaction.transaction_id, String).ilike(normalized_search),
                )
            )
        statement = select(WalletTransaction).where(*filters)
        total = await self.session.scalar(select(func.count()).select_from(statement.subquery())) or 0
        records = (
            await self.session.scalars(
                statement.order_by(WalletTransaction.created_at.desc())
                .offset((page - 1) * page_size)
                .limit(page_size)
            )
        ).all()
        return list(records), total

    async def recent_transactions(self, user_id: UUID, limit: int = 10) -> list[WalletTransaction]:
        records = await self.session.scalars(
            select(WalletTransaction)
            .where(WalletTransaction.user_id == user_id)
            .order_by(WalletTransaction.created_at.desc())
            .limit(limit)
        )
        return list(records)

    @staticmethod
    def _category_types(category: WalletHistoryFilter) -> tuple[WalletTransactionType, ...]:
        category_types = {
            WalletHistoryFilter.deposit: (WalletTransactionType.deposit,),
            WalletHistoryFilter.withdraw: (WalletTransactionType.withdraw,),
            WalletHistoryFilter.winning: (WalletTransactionType.winning,),
            WalletHistoryFilter.game: (WalletTransactionType.game_entry,),
            WalletHistoryFilter.refund: (WalletTransactionType.refund,),
            WalletHistoryFilter.admin: (
                WalletTransactionType.admin_credit,
                WalletTransactionType.admin_debit,
            ),
        }
        return category_types[category]
