from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field
from app.models.game import GameStatus


class GameCreate(BaseModel):
    name: str = Field(min_length=3, max_length=80, pattern=r".*\S.*")
    max_players: int = Field(default=4, ge=2, le=4)


class GameResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    host_id: UUID
    status: GameStatus
    max_players: int
    created_at: datetime


class GamePage(BaseModel):
    items: list[GameResponse]
    total: int
    page: int
    page_size: int
