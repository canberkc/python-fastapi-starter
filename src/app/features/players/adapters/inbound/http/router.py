from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.features.players.application.use_cases.add_player import AddPlayer
from app.features.players.application.use_cases.list_players import (
    DEFAULT_LIMIT,
    MAX_LIMIT,
    MAX_OFFSET,
    ListPlayers,
)
from app.features.players.application.use_cases.remove_player import RemovePlayer

from .dependencies import get_add_player, get_list_players, get_remove_player
from .schemas import CreatePlayer, PlayerResponse, PlayersResponse

router = APIRouter(prefix="/players", tags=["players"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def add_player(
    body: CreatePlayer, use_case: Annotated[AddPlayer, Depends(get_add_player)]
) -> PlayerResponse:
    player = await use_case.execute(
        first_name=body.first_name,
        last_name=body.last_name,
        position=body.position,
        jersey_number=body.jersey_number,
    )
    return PlayerResponse.model_validate(player)


@router.get("")
async def list_players(
    use_case: Annotated[ListPlayers, Depends(get_list_players)],
    limit: Annotated[int, Query(ge=1, le=MAX_LIMIT)] = DEFAULT_LIMIT,
    offset: Annotated[int, Query(ge=0, le=MAX_OFFSET)] = 0,
) -> PlayersResponse:
    page = await use_case.execute(limit=limit, offset=offset)
    return PlayersResponse.model_validate(page)


@router.delete(
    "/{player_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"description": "Player not found"}},
)
async def remove_player(
    player_id: UUID, use_case: Annotated[RemovePlayer, Depends(get_remove_player)]
) -> None:
    await use_case.execute(player_id)
