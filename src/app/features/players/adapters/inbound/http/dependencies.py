from typing import Annotated

from fastapi import Depends

from app.bootstrap import DatabaseSession
from app.features.players.adapters.outbound.persistence.repository import SQLAlchemyPlayerRepository
from app.features.players.application.ports import PlayerRepository
from app.features.players.application.use_cases.add_player import AddPlayer
from app.features.players.application.use_cases.list_players import ListPlayers
from app.features.players.application.use_cases.remove_player import RemovePlayer


async def get_repository(session: DatabaseSession) -> PlayerRepository:
    return SQLAlchemyPlayerRepository(session)


Repository = Annotated[PlayerRepository, Depends(get_repository)]


async def get_add_player(repository: Repository) -> AddPlayer:
    return AddPlayer(repository)


async def get_list_players(repository: Repository) -> ListPlayers:
    return ListPlayers(repository)


async def get_remove_player(repository: Repository) -> RemovePlayer:
    return RemovePlayer(repository)
