from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_admin
from app.db.session import get_db_session
from app.models.kyc import KYCRequest, KYCStatus
from app.models.user import User
from app.repositories.kyc_repository import KYCRepository
from app.schemas.kyc import KYCPage, KYCResponse, KYCReview

router = APIRouter()


@router.get("", response_model=KYCPage, summary="List all KYC requests (admin)")
async def list_kyc(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status_filter: KYCStatus | None = Query(None, alias="status"),
    _: User = Depends(get_current_admin),
    session: AsyncSession = Depends(get_db_session),
) -> KYCPage:
    items, total = await KYCRepository(session).list(page, page_size, status_filter)
    return KYCPage(items=items, total=total, page=page, page_size=page_size)


@router.get("/{kyc_id}", response_model=KYCResponse, summary="Get single KYC request (admin)")
async def get_kyc(
    kyc_id: UUID,
    _: User = Depends(get_current_admin),
    session: AsyncSession = Depends(get_db_session),
) -> KYCRequest:
    kyc = await KYCRepository(session).get(kyc_id)
    if not kyc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="KYC request not found")
    return kyc


@router.post("/{kyc_id}/approve", response_model=KYCResponse, summary="Approve a KYC request")
async def approve_kyc(
    kyc_id: UUID,
    payload: KYCReview,
    admin: User = Depends(get_current_admin),
    session: AsyncSession = Depends(get_db_session),
) -> KYCRequest:
    repo = KYCRepository(session)
    kyc = await repo.get(kyc_id)
    if not kyc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="KYC request not found")
    if kyc.status != KYCStatus.pending:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"KYC request is already {kyc.status.value}",
        )
    kyc.status = KYCStatus.approved
    kyc.reviewed_by = admin.id
    kyc.reason = payload.reason
    await session.commit()
    await session.refresh(kyc)
    return kyc


@router.post("/{kyc_id}/reject", response_model=KYCResponse, summary="Reject a KYC request")
async def reject_kyc(
    kyc_id: UUID,
    payload: KYCReview,
    admin: User = Depends(get_current_admin),
    session: AsyncSession = Depends(get_db_session),
) -> KYCRequest:
    repo = KYCRepository(session)
    kyc = await repo.get(kyc_id)
    if not kyc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="KYC request not found")
    if kyc.status != KYCStatus.pending:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"KYC request is already {kyc.status.value}",
        )
    kyc.status = KYCStatus.rejected
    kyc.reviewed_by = admin.id
    kyc.reason = payload.reason
    await session.commit()
    await session.refresh(kyc)
    return kyc
