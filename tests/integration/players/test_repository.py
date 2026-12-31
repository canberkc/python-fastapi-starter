from dataclasses import replace
from datetime import timedelta
from uuid import UUID

import pytest
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker

from app.features.players.adapters.outbound.persistence.repository import SQLAlchemyPlayerRepository
from app.features.players.domain.entities import Player, Position


@pytest.fixture
def player() -> Player:
    return Player(first_name="Luka", last_name="Doncic", position=Position.PG, jersey_number=77)


async def test_persistence_across_transactions(database: AsyncEngine, player: Player) -> None:
    sessions = async_sessionmaker(database)
    async with sessions.begin() as session:
        await SQLAlchemyPlayerRepository(session).add(player)

    async with sessions.begin() as session:
        repo = SQLAlchemyPlayerRepository(session)
        assert await repo.list_players(limit=20, offset=0) == ([player], 1)
        assert await repo.remove(player.id)
        assert not await repo.remove(player.id)

    async with sessions.begin() as session:
        assert await SQLAlchemyPlayerRepository(session).list_players(limit=20, offset=0) == ([], 0)


async def test_rollback_after_flush(database: AsyncEngine, player: Player) -> None:
    sessions = async_sessionmaker(database)
    with pytest.raises(RuntimeError, match="abort"):
        async with sessions.begin() as session:
            repo = SQLAlchemyPlayerRepository(session)
            await repo.add(player)
            assert await repo.list_players(limit=1, offset=0) == ([player], 1)
            raise RuntimeError("abort")

    async with sessions.begin() as session:
        assert await SQLAlchemyPlayerRepository(session).list_players(limit=1, offset=0) == ([], 0)


async def test_order_and_count_across_pages(database: AsyncEngine, player: Player) -> None:
    older = replace(player, id=UUID(int=3), created_at=player.created_at - timedelta(seconds=1))
    first = replace(player, id=UUID(int=2))
    second = replace(player, id=UUID(int=1))
    async with async_sessionmaker(database).begin() as session:
        repo = SQLAlchemyPlayerRepository(session)
        for record in [second, older, first]:
            await repo.add(record)
        assert await repo.list_players(limit=1, offset=0) == ([first], 3)
        assert await repo.list_players(limit=2, offset=1) == ([second, older], 3)
        assert await repo.list_players(limit=1, offset=10) == ([], 3)
