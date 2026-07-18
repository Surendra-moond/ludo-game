from datetime import datetime, timedelta, timezone
from hashlib import sha256
from uuid import uuid4

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_jwt,
    hash_password,
    verify_password,
)
from app.models.otp import OTPCode
from app.models.user import User
from app.repositories.otp_repository import OtpRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import UserCreate


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.users = UserRepository(session)
        self.otps = OtpRepository(session)

    async def register(self, payload: UserCreate) -> User:
        if await self.users.get_by_email(payload.email):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already registered")
        if await self.users.get_by_username(payload.username):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username is already taken")
        user = User(
            email=payload.email,
            username=payload.username,
            password_hash=hash_password(payload.password),
        )
        return await self.users.add(user)

    async def authenticate(self, email: str, password: str) -> User:
        user = await self.users.get_by_email(email.strip().lower())
        if not user or not verify_password(password, user.password_hash):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
        return user

    async def send_otp(self, phone_number: str) -> None:
        settings = get_settings()
        normalized_phone = phone_number.strip()
        if not normalized_phone.startswith("+91") or len(normalized_phone) != 13 or not normalized_phone[1:].isdigit():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only Indian phone numbers are supported.")

        cutoff = datetime.now(timezone.utc) - timedelta(hours=1)
        sent_count = await self.otps.count_recent_requests(normalized_phone, cutoff)
        if sent_count >= settings.otp_max_requests_per_hour:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Maximum OTP requests exceeded. Please try again later.",
            )

        code = f"{uuid4().int % 1000000:06d}"
        code_hash = sha256(code.encode("utf-8")).hexdigest()
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=settings.otp_code_expire_minutes)
        otp_code = OTPCode(
            phone_number=normalized_phone,
            code_hash=code_hash,
            expires_at=expires_at,
        )
        await self.otps.add(otp_code)

    async def verify_otp(self, phone_number: str, code: str) -> tuple[str, str]:
        normalized_phone = phone_number.strip()
        if not normalized_phone.startswith("+91") or len(normalized_phone) != 13 or not normalized_phone[1:].isdigit():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only Indian phone numbers are supported.")

        otp_code = await self.otps.get_active_code(normalized_phone)
        if not otp_code:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired OTP.")

        if sha256(code.strip().encode("utf-8")).hexdigest() != otp_code.code_hash:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired OTP.")

        await self.otps.consume(otp_code)
        user = await self._get_or_create_user_for_phone(normalized_phone)
        access_token = create_access_token(str(user.id))
        refresh_token = create_refresh_token(str(user.id))
        return access_token, refresh_token

    async def refresh_tokens(self, refresh_token: str) -> tuple[str, str]:
        try:
            payload = decode_jwt(refresh_token)
        except Exception as exc:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token.") from exc

        if payload.get("type") != "refresh":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token.")

        subject = payload.get("sub")
        if not isinstance(subject, str):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token.")

        access_token = create_access_token(subject)
        new_refresh_token = create_refresh_token(subject)
        return access_token, new_refresh_token

    async def _get_or_create_user_for_phone(self, phone_number: str) -> User:
        user = await self.users.get_by_phone(phone_number)
        if user:
            return user

        generated_username = phone_number.replace("+", "")
        generated_email = f"{generated_username}@phone.ludogame"
        user = User(
            email=generated_email,
            username=generated_username,
            phone_number=phone_number,
            password_hash=hash_password(uuid4().hex),
        )
        return await self.users.add(user)
