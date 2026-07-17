from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_current_admin, get_current_user
from app.db.session import get_db_session
from app.models.user import User
from app.models.withdrawal import WithdrawalStatus
from app.repositories.withdrawal_repository import WithdrawalRepository
from app.schemas.withdrawal import WithdrawalCreate, WithdrawalPage, WithdrawalPolicyResponse, WithdrawalPolicyUpdate, WithdrawalResponse, WithdrawalReview
from app.services.withdrawal_service import WithdrawalService

router=APIRouter(); admin_router=APIRouter()
@router.post("", response_model=WithdrawalResponse, status_code=status.HTTP_201_CREATED, summary="Create winning-balance withdrawal request")
async def create(payload: WithdrawalCreate, user: User=Depends(get_current_user), session: AsyncSession=Depends(get_db_session)): return await WithdrawalService(session).create(user,payload.amount)
@router.get("", response_model=WithdrawalPage)
async def mine(page:int=Query(1,ge=1),page_size:int=Query(20,ge=1,le=100),user:User=Depends(get_current_user),session:AsyncSession=Depends(get_db_session)):
    items,total=await WithdrawalRepository(session).list(user.id,page,page_size,None); return WithdrawalPage(items=items,total=total,page=page,page_size=page_size)
@router.get("/{request_id}",response_model=WithdrawalResponse)
async def one(request_id:UUID,user:User=Depends(get_current_user),session:AsyncSession=Depends(get_db_session)):
    item=await WithdrawalRepository(session).get(request_id)
    if not item or item.user_id!=user.id:
        raise HTTPException(status_code=404, detail="Withdrawal request not found")
    return item
@admin_router.get("/withdrawal-policy",response_model=WithdrawalPolicyResponse)
async def policy(_:User=Depends(get_current_admin),session:AsyncSession=Depends(get_db_session)): return await WithdrawalRepository(session).policy()
@admin_router.put("/withdrawal-policy",response_model=WithdrawalPolicyResponse)
async def update_policy(payload:WithdrawalPolicyUpdate,_:User=Depends(get_current_admin),session:AsyncSession=Depends(get_db_session)):
    p=await WithdrawalRepository(session).policy(); p.maximum_amount=payload.maximum_amount; await session.commit(); await session.refresh(p); return p
@admin_router.get("/withdrawals",response_model=WithdrawalPage)
async def all_requests(page:int=Query(1,ge=1),page_size:int=Query(20,ge=1,le=100),status_filter:WithdrawalStatus|None=Query(None,alias="status"),_:User=Depends(get_current_admin),session:AsyncSession=Depends(get_db_session)):
    items,total=await WithdrawalRepository(session).list(None,page,page_size,status_filter); return WithdrawalPage(items=items,total=total,page=page,page_size=page_size)
@admin_router.post("/withdrawals/{request_id}/{action}",response_model=WithdrawalResponse)
async def transition(request_id:UUID,action:WithdrawalStatus,payload:WithdrawalReview,admin:User=Depends(get_current_admin),session:AsyncSession=Depends(get_db_session)):
    return await WithdrawalService(session).transition(request_id,action,admin,payload.reason)
