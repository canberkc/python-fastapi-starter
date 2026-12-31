from uuid import UUID, uuid4

import pytest

from app.features.players.application.use_cases.add_player import AddPlayer
from app.features.players.application.use_cases.list_players import ListPlayers, PlayerPage
from app.features.players.application.use_cases.remove_player import RemovePlayer
from app.features.players.domain.entities import Player, Position
from app.features.players.domain.exceptions import InvalidPagination, InvalidPlayer, PlayerNotFound


class FakeRepository:
    def __init__(self) -> None:
        self.players: dict[UUID, Player] = {}

    async def add(self, player: Player) -> None:
        self.players[player.id] = player

    async def list_players(self, *, limit: int, offset: int) -> tuple[list[Player], int]:
        players = sorted(self.players.values(), key=lambda p: (p.created_at, p.id), reverse=True)
        return players[offset : offset + limit], len(players)

    async def remove(self, player_id: UUID) -> bool:
        return self.players.pop(player_id, None) is not None


async def test_player_lifecycle() -> None:
    repo = FakeRepository()
    players = ListPlayers(repo)
    assert await players.execute() == PlayerPage([], 0, 20, 0)
    player = await AddPlayer(repo).execute(
        first_name=" Luka ", last_name="Doncic", position=Position.PG, jersey_number=77
    )
    assert player.first_name == "Luka"
    assert await players.execute() == PlayerPage([player], 1, 20, 0)
    assert await players.execute(limit=1, offset=1) == PlayerPage([], 1, 1, 1)
    await RemovePlayer(repo).execute(player.id)
    assert not repo.players


async def test_invalid_player_is_never_saved() -> None:
    repo = FakeRepository()
    with pytest.raises(InvalidPlayer):
        await AddPlayer(repo).execute(
            first_name=" ", last_name="Doncic", position=Position.PG, jersey_number=77
        )
    assert not repo.players


async def test_unknown_player() -> None:
    with pytest.raises(PlayerNotFound):
        await RemovePlayer(FakeRepository()).execute(uuid4())


@pytest.mark.parametrize(("limit", "offset"), [(0, 0), (101, 0), (1, -1)])
async def test_invalid_page(limit: int, offset: int) -> None:
    with pytest.raises(InvalidPagination):
        await ListPlayers(FakeRepository()).execute(limit=limit, offset=offset)
