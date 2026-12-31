from dataclasses import dataclass

from ...domain.entities import Player
from ...domain.exceptions import InvalidPagination
from ..ports import PlayerRepository

DEFAULT_LIMIT = 20
MAX_LIMIT = 100
MAX_OFFSET = 2**63 - 1


@dataclass(frozen=True)
class PlayerPage:
    items: list[Player]
    total: int
    limit: int
    offset: int


@dataclass
class ListPlayers:
    repository: PlayerRepository

    async def execute(self, *, limit: int = DEFAULT_LIMIT, offset: int = 0) -> PlayerPage:
        if not 1 <= limit <= MAX_LIMIT or not 0 <= offset <= MAX_OFFSET:
            raise InvalidPagination("Invalid limit or offset")
        items, total = await self.repository.list_players(limit=limit, offset=offset)
        return PlayerPage(items=items, total=total, limit=limit, offset=offset)
