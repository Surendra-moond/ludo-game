from decimal import Decimal
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.kyc import KYCStatus
from app.models.user import UserRole
from app.models.withdrawal import WithdrawalStatus
from app.schemas.wallet import WalletTransactionResponse


class AdminUser(BaseModel):
    """Compact user row shown in search results."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str
    username: str
    role: UserRole
    created_at: datetime


class AdminUserDetail(BaseModel):
    """Full user record with wallet + KYC summary."""
    id: UUID
    email: str
    username: str
    role: UserRole
    created_at: datetime
    # wallet
    balance: Decimal
    winning_balance: Decimal
    bonus_balance: Decimal
    locked_balance: Decimal
    # kyc
    kyc_status: KYCStatus | None = None


class AdminAdjustment(BaseModel):
    amount: Decimal = Field(gt=0, max_digits=18, decimal_places=2)
    description: str = Field(min_length=1, max_length=500)


class AdminStats(BaseModel):
    """Dashboard statistics card data."""
    users: int
    deposits: Decimal
    withdrawals: Decimal
    transactions: int
    pending_withdrawals: int
    pending_kyc: int
    recent_transactions: list[WalletTransactionResponse] = []


class AdminRoleUpdate(BaseModel):
    """Super-admin changes a user's role."""
    role: UserRole = Field(description="Target role: user, admin, or super_admin")
