from fastapi import APIRouter, Depends, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_current_user
from app.core.rate_limit import limiter
from app.core.security import create_access_token, create_refresh_token
from app.db.session import get_db_session
from app.models.user import User
from app.schemas.auth import (
    RefreshTokenRequest,
    SendOtpRequest,
    TokenResponse,
    UserCreate,
    UserResponse,
    VerifyOtpRequest,
)
from app.services.auth_service import AuthService

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("10/minute")
async def register(request: Request, payload: UserCreate, session: AsyncSession = Depends(get_db_session)) -> User:
    return await AuthService(session).register(payload)


@router.post("/send-otp")
@limiter.limit("10/minute")
async def send_otp(request: Request, payload: SendOtpRequest, session: AsyncSession = Depends(get_db_session)) -> dict[str, bool]:
    await AuthService(session).send_otp(payload.phone_number)
    return {"ok": True}


@router.post("/verify-otp", response_model=TokenResponse)
@limiter.limit("10/minute")
async def verify_otp(request: Request, payload: VerifyOtpRequest, session: AsyncSession = Depends(get_db_session)) -> TokenResponse:
    access_token, refresh_token = await AuthService(session).verify_otp(payload.phone_number, payload.code)
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@router.post("/refresh", response_model=TokenResponse)
@limiter.limit("10/minute")
async def refresh(request: Request, payload: RefreshTokenRequest, session: AsyncSession = Depends(get_db_session)) -> TokenResponse:
    access_token, refresh_token = await AuthService(session).refresh_tokens(payload.refresh_token)
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@router.post("/login", response_model=TokenResponse)
@limiter.limit("10/minute")
async def login(request: Request, form_data: OAuth2PasswordRequestForm = Depends(), session: AsyncSession = Depends(get_db_session)) -> TokenResponse:
    user = await AuthService(session).authenticate(form_data.username, form_data.password)
    access_token = create_access_token(str(user.id))
    refresh_token = create_refresh_token(str(user.id))
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@router.get("/me", response_model=UserResponse)
async def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user
