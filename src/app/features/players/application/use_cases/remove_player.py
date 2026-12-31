from dataclasses import dataclass
from uuid import UUID

from ...domain.exceptions import PlayerNotFound
from ..ports import PlayerRepository


@dataclass
class RemovePlayer:
    repository: PlayerRepository

    async def execute(self, player_id: UUID) -> None:
        if not await self.repository.remove(player_id):
            raise PlayerNotFound(f"Player {player_id} was not found")
