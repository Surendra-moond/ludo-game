from uuid import UUID
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_current_user
from app.db.session import get_db_session
from app.models.game import GameStatus
from app.models.user import User
from app.repositories.game_repository import GameRepository
from app.schemas.game import GameCreate, GamePage, GameResponse
from app.services.game_service import GameService

router = APIRouter()


@router.post("", response_model=GameResponse, status_code=status.HTTP_201_CREATED)
async def create_game(payload: GameCreate, current_user: User = Depends(get_current_user), session: AsyncSession = Depends(get_db_session)) -> GameResponse:
    return await GameService(session).create(payload, current_user)


@router.get("", response_model=GamePage)
async def list_games(page: int = Query(default=1, ge=1), page_size: int = Query(default=20, ge=1, le=100), status_filter: GameStatus | None = Query(default=None, alias="status"), search: str | None = Query(default=None, min_length=1, max_length=80), session: AsyncSession = Depends(get_db_session)) -> GamePage:
    games, total = await GameRepository(session).list(page, page_size, status_filter, search)
    return GamePage(items=games, total=total, page=page, page_size=page_size)


@router.get("/{game_id}", response_model=GameResponse)
async def get_game(game_id: UUID, session: AsyncSession = Depends(get_db_session)) -> GameResponse:
    return await GameService(session).get(game_id)
