from datetime import datetime, timezone
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.otp import OTPCode


class OtpRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add(self, otp_code: OTPCode) -> OTPCode:
        self.session.add(otp_code)
        await self.session.commit()
        await self.session.refresh(otp_code)
        return otp_code

    async def count_recent_requests(self, phone_number: str, since: datetime) -> int:
        statement = select(func.count()).select_from(OTPCode).where(
            OTPCode.phone_number == phone_number,
            OTPCode.created_at >= since,
        )
        return await self.session.scalar(statement) or 0

    async def get_active_code(self, phone_number: str) -> OTPCode | None:
        statement = (
            select(OTPCode)
            .where(
                OTPCode.phone_number == phone_number,
                OTPCode.is_consumed == False,
                OTPCode.expires_at > datetime.now(timezone.utc),
            )
            .order_by(OTPCode.created_at.desc())
            .limit(1)
        )
        return await self.session.scalar(statement)

    async def consume(self, otp_code: OTPCode) -> None:
        otp_code.is_consumed = True
        await self.session.commit()
