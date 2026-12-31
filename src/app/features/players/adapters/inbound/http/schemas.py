from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.features.players.domain.entities import Position


class CreatePlayer(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    first_name: str = Field(min_length=1)
    last_name: str = Field(min_length=1)
    position: Position
    jersey_number: int = Field(strict=True, ge=0, le=99)


class PlayerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    first_name: str
    last_name: str
    position: Position
    jersey_number: int
    created_at: datetime


class PlayersResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    items: list[PlayerResponse]
    total: int
    limit: int
    offset: int
