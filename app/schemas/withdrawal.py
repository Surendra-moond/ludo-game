from datetime import datetime
from decimal import Decimal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field
from app.models.withdrawal import WithdrawalStatus

class WithdrawalCreate(BaseModel): amount: Decimal = Field(ge=100, max_digits=18, decimal_places=2)
class WithdrawalReview(BaseModel): reason: str | None = Field(default=None, max_length=500)
class WithdrawalResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID; user_id: UUID; amount: Decimal; status: WithdrawalStatus; reason: str | None; created_at: datetime; updated_at: datetime
class WithdrawalPage(BaseModel): items: list[WithdrawalResponse]; total: int; page: int; page_size: int
class WithdrawalPolicyResponse(BaseModel): model_config = ConfigDict(from_attributes=True); maximum_amount: Decimal
class WithdrawalPolicyUpdate(BaseModel): maximum_amount: Decimal = Field(ge=100, max_digits=18, decimal_places=2)
