from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_admin, get_current_super_admin
from app.db.session import get_db_session
from app.models.user import User, UserRole
from app.models.wallet import (
    UserWallet,
    WalletTransaction,
    WalletTransactionStatus,
    WalletTransactionType,
)
from app.models.withdrawal import WithdrawalRequest, WithdrawalStatus
from app.repositories.kyc_repository import KYCRepository
from app.repositories.user_repository import UserRepository
from app.repositories.wallet_repository import WalletRepository
from app.schemas.admin_wallet import (
    AdminAdjustment,
    AdminRoleUpdate,
    AdminStats,
    AdminUser,
    AdminUserDetail,
)
from app.schemas.wallet import WalletResponse, WalletTransactionResponse, WalletTransactionPage, WalletTransactionResponse
from app.services.wallet_service import WalletService

router = APIRouter()


# ---------------------------------------------------------------------------
# User Management
# ---------------------------------------------------------------------------


@router.get("/users", response_model=list[AdminUser], summary="Search users by email or username")
async def search_users(
    q: str = Query(min_length=1, max_length=100),
    _: User = Depends(get_current_admin),
    session: AsyncSession = Depends(get_db_session),
) -> list[User]:
    return await UserRepository(session).search(q)


@router.get(
    "/users/{user_id}",
    response_model=AdminUserDetail,
    summary="Get full user profile with wallet & KYC status",
)
async def user_detail(
    user_id: UUID,
    _: User = Depends(get_current_admin),
    session: AsyncSession = Depends(get_db_session),
) -> AdminUserDetail:
    user = await UserRepository(session).get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    wallet = await WalletRepository(session).get_or_create_wallet(user_id)
    await session.commit()

    kyc = await KYCRepository(session).get_by_user(user_id)

    return AdminUserDetail(
        id=user.id,
        email=user.email,
        username=user.username,
        role=user.role,
        created_at=user.created_at,
        balance=wallet.balance,
        winning_balance=wallet.winning_balance,
        bonus_balance=wallet.bonus_balance,
        locked_balance=wallet.locked_balance,
        kyc_status=kyc.status if kyc else None,
    )


@router.put(
    "/users/{user_id}/role",
    response_model=AdminUser,
    summary="Change a user's role (super_admin only)",
)
async def update_role(
    user_id: UUID,
    payload: AdminRoleUpdate,
    _: User = Depends(get_current_super_admin),
    session: AsyncSession = Depends(get_db_session),
) -> User:
    user = await UserRepository(session).get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.role = payload.role
    # keep legacy flag in sync
    user.is_admin = payload.role in {UserRole.admin, UserRole.super_admin}
    await session.commit()
    await session.refresh(user)
    return user


# ---------------------------------------------------------------------------
# Wallet Operations
# ---------------------------------------------------------------------------


@router.get(
    "/users/{user_id}/wallet",
    response_model=WalletResponse,
    summary="View a user's wallet balances",
)
async def wallet(
    user_id: UUID,
    _: User = Depends(get_current_admin),
    session: AsyncSession = Depends(get_db_session),
) -> WalletResponse:
    w = await WalletRepository(session).get_or_create_wallet(user_id)
    await session.commit()
    recent = await WalletRepository(session).recent_transactions(user_id)
    return WalletResponse(
        current_balance=w.balance,
        winning_balance=w.winning_balance,
        bonus_balance=w.bonus_balance,
        recent_transactions=recent,
    )


@router.post("/users/{user_id}/credit", summary="Credit funds to a user's wallet")
async def credit(
    user_id: UUID,
    payload: AdminAdjustment,
    admin: User = Depends(get_current_admin),
    session: AsyncSession = Depends(get_db_session),
) -> WalletTransactionResponse:
    return await WalletService(session).record_successful_transaction(
        user_id,
        WalletTransactionType.admin_credit,
        payload.amount,
        f"Admin {admin.username}: {payload.description}",
    )


@router.post("/users/{user_id}/debit", summary="Debit funds from a user's wallet")
async def debit(
    user_id: UUID,
    payload: AdminAdjustment,
    admin: User = Depends(get_current_admin),
    session: AsyncSession = Depends(get_db_session),
) -> WalletTransactionResponse:
    return await WalletService(session).record_successful_transaction(
        user_id,
        WalletTransactionType.admin_debit,
        payload.amount,
        f"Admin {admin.username}: {payload.description}",
    )


# ---------------------------------------------------------------------------
# Transaction Views
# ---------------------------------------------------------------------------


@router.get(
    "/users/{user_id}/transactions",
    response_model=WalletTransactionPage,
    summary="View all transactions for a specific user",
)
async def user_transactions(
    user_id: UUID,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _: User = Depends(get_current_admin),
    session: AsyncSession = Depends(get_db_session),
) -> WalletTransactionPage:
    stmt = (
        select(WalletTransaction)
        .where(WalletTransaction.user_id == user_id)
        .order_by(WalletTransaction.created_at.desc())
    )
    total = await session.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    items = list(
        (await session.scalars(stmt.offset((page - 1) * page_size).limit(page_size))).all()
    )
    return WalletTransactionPage(items=items, total=total, page=page, page_size=page_size)


@router.get(
    "/transactions",
    response_model=WalletTransactionPage,
    summary="View all transactions (all users, paginated)",
)
async def all_transactions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    tx_type: WalletTransactionType | None = Query(None, alias="type"),
    _: User = Depends(get_current_admin),
    session: AsyncSession = Depends(get_db_session),
) -> WalletTransactionPage:
    stmt = select(WalletTransaction).order_by(WalletTransaction.created_at.desc())
    if tx_type:
        stmt = stmt.where(WalletTransaction.type == tx_type)
    total = await session.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    items = list(
        (await session.scalars(stmt.offset((page - 1) * page_size).limit(page_size))).all()
    )
    return WalletTransactionPage(items=items, total=total, page=page, page_size=page_size)


@router.get(
    "/deposits",
    response_model=WalletTransactionPage,
    summary="View all deposit transactions",
)
async def all_deposits(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _: User = Depends(get_current_admin),
    session: AsyncSession = Depends(get_db_session),
) -> WalletTransactionPage:
    stmt = (
        select(WalletTransaction)
        .where(WalletTransaction.type == WalletTransactionType.deposit)
        .order_by(WalletTransaction.created_at.desc())
    )
    total = await session.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    items = list(
        (await session.scalars(stmt.offset((page - 1) * page_size).limit(page_size))).all()
    )
    return WalletTransactionPage(items=items, total=total, page=page, page_size=page_size)


@router.get(
    "/withdrawals-list",
    response_model=WalletTransactionPage,
    summary="View all withdrawal transactions",
)
async def all_withdrawal_transactions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _: User = Depends(get_current_admin),
    session: AsyncSession = Depends(get_db_session),
) -> WalletTransactionPage:
    stmt = (
        select(WalletTransaction)
        .where(WalletTransaction.type == WalletTransactionType.withdraw)
        .order_by(WalletTransaction.created_at.desc())
    )
    total = await session.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    items = list(
        (await session.scalars(stmt.offset((page - 1) * page_size).limit(page_size))).all()
    )
    return WalletTransactionPage(items=items, total=total, page=page, page_size=page_size)


# ---------------------------------------------------------------------------
# Dashboard Statistics
# ---------------------------------------------------------------------------


@router.get("/statistics", response_model=AdminStats, summary="Admin dashboard statistics")
async def stats(
    _: User = Depends(get_current_admin),
    session: AsyncSession = Depends(get_db_session),
) -> AdminStats:
    deposits = await session.scalar(
        select(func.coalesce(func.sum(WalletTransaction.amount), 0)).where(
            WalletTransaction.type == WalletTransactionType.deposit,
            WalletTransaction.status == WalletTransactionStatus.success,
        )
    ) or Decimal("0")

    withdrawals = await session.scalar(
        select(func.coalesce(func.sum(WalletTransaction.amount), 0)).where(
            WalletTransaction.type == WalletTransactionType.withdraw,
            WalletTransaction.status == WalletTransactionStatus.success,
        )
    ) or Decimal("0")

    pending_withdrawals = await session.scalar(
        select(func.count(WithdrawalRequest.id)).where(
            WithdrawalRequest.status == WithdrawalStatus.pending
        )
    ) or 0

    pending_kyc = await KYCRepository(session).count_pending()

    # Last 10 transactions for the recent activity feed
    recent_stmt = (
        select(WalletTransaction)
        .order_by(WalletTransaction.created_at.desc())
        .limit(10)
    )
    recent_rows = list((await session.scalars(recent_stmt)).all())
    recent_transactions = [WalletTransactionResponse.model_validate(r) for r in recent_rows]

    return AdminStats(
        users=await session.scalar(select(func.count()).select_from(User)) or 0,
        deposits=deposits,
        withdrawals=withdrawals,
        transactions=await session.scalar(select(func.count()).select_from(WalletTransaction)) or 0,
        pending_withdrawals=pending_withdrawals,
        pending_kyc=pending_kyc,
        recent_transactions=recent_transactions,
    )
