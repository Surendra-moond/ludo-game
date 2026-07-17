from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.kyc import DocumentType, KYCStatus


class KYCCreate(BaseModel):
    """Submitted by a player to start the KYC process."""
    document_type: DocumentType
    document_number: str = Field(min_length=3, max_length=50)
    document_url: str = Field(min_length=5, max_length=1000, description="URL to the uploaded document image")


class KYCResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    document_type: DocumentType
    document_number: str
    document_url: str
    status: KYCStatus
    reason: str | None
    reviewed_by: UUID | None
    created_at: datetime
    updated_at: datetime


class KYCPage(BaseModel):
    items: list[KYCResponse]
    total: int
    page: int
    page_size: int


class KYCReview(BaseModel):
    reason: str | None = Field(default=None, max_length=500)
