from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.game import Game
from app.models.user import User
from app.repositories.game_repository import GameRepository
from app.schemas.game import GameCreate


class GameService:
    def __init__(self, session: AsyncSession) -> None:
        self.games = GameRepository(session)

    async def create(self, payload: GameCreate, owner: User) -> Game:
        return await self.games.add(Game(name=payload.name.strip(), max_players=payload.max_players, host_id=owner.id))

    async def get(self, game_id: UUID) -> Game:
        game = await self.games.get_by_id(game_id)
        if not game:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")
        return game
