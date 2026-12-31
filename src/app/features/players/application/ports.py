from typing import Protocol
from uuid import UUID

from ..domain.entities import Player


class PlayerRepository(Protocol):
    async def add(self, player: Player) -> None: ...

    async def list_players(self, *, limit: int, offset: int) -> tuple[list[Player], int]:
        """Return the requested page (newest first, then descending ID) and total count."""
        ...

    async def remove(self, player_id: UUID) -> bool:
        """Return whether a player was deleted."""
        ...
