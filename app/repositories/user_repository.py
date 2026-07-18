from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.models.user import User


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_email(self, email: str) -> User | None:
        return await self.session.scalar(select(User).where(User.email == email))

    async def get_by_username(self, username: str) -> User | None:
        return await self.session.scalar(select(User).where(User.username == username))

    async def get_by_phone(self, phone_number: str) -> User | None:
        return await self.session.scalar(select(User).where(User.phone_number == phone_number))

    async def get_by_id(self, user_id: UUID) -> User | None:
        return await self.session.get(User, user_id)

    async def search(self, query: str, limit: int = 20) -> list[User]:
        statement = select(User).where(
            (User.email.ilike(f"%{query.strip()}%")) | (User.username.ilike(f"%{query.strip()}%"))
        ).limit(limit)
        return list((await self.session.scalars(statement)).all())

    async def add(self, user: User) -> User:
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user
