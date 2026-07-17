from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.db.session import get_db_session
from app.models.user import User
from app.models.wallet import WalletTransactionStatus
from app.core.config import get_settings
from app.payments.orders import verify_webhook_signature
from app.repositories.wallet_repository import WalletRepository
from app.schemas.wallet import (
    DepositOrderCreate,
    DepositOrderResponse,
    PaymentVerificationResponse,
    RazorpayPaymentVerification,
    RazorpayWebhookResponse,
    WalletHistoryFilter,
    WalletResponse,
    WalletTransactionCreate,
    WalletTransactionPage,
    WalletTransactionResponse,
)
from app.services.wallet_service import WalletService

router = APIRouter()


@router.post(
    "/deposits/verify",
    response_model=PaymentVerificationResponse,
    summary="Verify Razorpay Checkout payment",
)
async def verify_deposit_payment(
    payload: RazorpayPaymentVerification,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> PaymentVerificationResponse:
    transaction, credited = await WalletService(session).verify_razorpay_payment(current_user, payload)
    return PaymentVerificationResponse(transaction=transaction, verified=True, credited=credited)


@router.post(
    "/webhooks/razorpay",
    response_model=RazorpayWebhookResponse,
    summary="Receive Razorpay payment webhooks",
    description=(
        "Razorpay server-to-server endpoint. It verifies the raw body against "
        "`X-Razorpay-Signature` and deduplicates `X-Razorpay-Event-Id`."
    ),
)
async def razorpay_webhook(
    request: Request,
    razorpay_signature: str | None = Header(default=None, alias="X-Razorpay-Signature"),
    razorpay_event_id: str | None = Header(default=None, alias="X-Razorpay-Event-Id"),
    session: AsyncSession = Depends(get_db_session),
) -> RazorpayWebhookResponse:
    raw_body = await request.body()
    settings = get_settings()
    if not razorpay_signature or not razorpay_event_id or not settings.razorpay_webhook_secret:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid webhook authentication")
    if not verify_webhook_signature(
        raw_body=raw_body,
        signature=razorpay_signature,
        secret=settings.razorpay_webhook_secret.get_secret_value(),
    ):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid webhook signature")
    try:
        body = await request.json()
        event_type = body["event"]
        payment = body["payload"]["payment"]["entity"]
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid Razorpay webhook payload") from error
    if event_type not in {"payment.captured", "payment.failed"}:
        return RazorpayWebhookResponse()
    duplicate = await WalletService(session).process_razorpay_webhook(
        event_id=razorpay_event_id, event_type=event_type, payment=payment
    )
    return RazorpayWebhookResponse(duplicate=duplicate)


@router.post(
    "/deposits/orders",
    response_model=DepositOrderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a deposit payment order",
    description=(
        "Validates the minimum deposit, saves a pending deposit transaction, and returns a "
        "Razorpay order details for Checkout. The wallet is credited only after a verified capture webhook."
    ),
)
async def create_deposit_order(
    payload: DepositOrderCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> DepositOrderResponse:
    transaction, payment_order = await WalletService(session).create_deposit_order(
        current_user, payload
    )
    return DepositOrderResponse(transaction=transaction, payment_order=payment_order)


@router.get(
    "",
    response_model=WalletResponse,
    summary="Get wallet summary",
    description="Returns the authenticated player's balances and ten most recent wallet transactions.",
)
async def get_wallet(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> WalletResponse:
    wallet = await WalletService(session).get_wallet(current_user)
    recent_transactions = await WalletRepository(session).recent_transactions(current_user.id)
    return WalletResponse(
        current_balance=wallet.balance,
        winning_balance=wallet.winning_balance,
        bonus_balance=wallet.bonus_balance,
        recent_transactions=recent_transactions,
    )


@router.get(
    "/history",
    response_model=WalletTransactionPage,
    summary="Get wallet transaction history",
    description=(
        "Returns the authenticated player's transaction history. Search matches the description "
        "or transaction ID; category groups related transaction types."
    ),
)
async def get_wallet_history(
    page: int = Query(default=1, ge=1, description="One-based page number."),
    page_size: int = Query(default=20, ge=1, le=100, description="Records per page."),
    search: str | None = Query(
        default=None,
        min_length=1,
        max_length=100,
        pattern=r".*\S.*",
        description="Case-insensitive description or transaction-ID search.",
    ),
    category: WalletHistoryFilter | None = Query(
        default=None,
        description="Transaction group: deposit, withdraw, winning, game, refund, or admin.",
    ),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> WalletTransactionPage:
    transactions, total = await WalletRepository(session).list_transactions(
        current_user.id, page, page_size, search=search, category=category
    )
    return WalletTransactionPage(items=transactions, total=total, page=page, page_size=page_size)


@router.post(
    "/transactions", response_model=WalletTransactionResponse, status_code=status.HTTP_201_CREATED
)
async def create_transaction(
    payload: WalletTransactionCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> WalletTransactionResponse:
    return await WalletService(session).create_player_transaction(current_user, payload)


@router.get("/transactions", response_model=WalletTransactionPage)
async def list_transactions(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    status_filter: WalletTransactionStatus | None = Query(default=None, alias="status"),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> WalletTransactionPage:
    transactions, total = await WalletRepository(session).list_transactions(
        current_user.id, page, page_size, status_filter
    )
    return WalletTransactionPage(items=transactions, total=total, page=page, page_size=page_size)


@router.get("/transactions/{transaction_id}", response_model=WalletTransactionResponse)
async def get_transaction(
    transaction_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> WalletTransactionResponse:
    transaction = await WalletRepository(session).get_user_transaction(current_user.id, transaction_id)
    if not transaction:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")
    return transaction


@router.post("/transactions/{transaction_id}/cancel", response_model=WalletTransactionResponse)
async def cancel_transaction(
    transaction_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> WalletTransactionResponse:
    return await WalletService(session).cancel_player_transaction(current_user, transaction_id)
