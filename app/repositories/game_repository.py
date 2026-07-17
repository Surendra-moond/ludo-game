from uuid import UUID
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.game import Game, GameStatus


class GameRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add(self, game: Game) -> Game:
        self.session.add(game)
        await self.session.commit()
        await self.session.refresh(game)
        return game

    async def get_by_id(self, game_id: UUID) -> Game | None:
        return await self.session.get(Game, game_id)

    async def list(self, page: int, page_size: int, status: GameStatus | None, query: str | None) -> tuple[list[Game], int]:
        filters = []
        if status:
            filters.append(Game.status == status)
        if query:
            filters.append(Game.name.ilike(f"%{query.strip()}%"))
        statement = select(Game).where(*filters).order_by(Game.created_at.desc())
        total = await self.session.scalar(select(func.count()).select_from(statement.subquery())) or 0
        games = (await self.session.scalars(statement.offset((page - 1) * page_size).limit(page_size))).all()
        return list(games), total
