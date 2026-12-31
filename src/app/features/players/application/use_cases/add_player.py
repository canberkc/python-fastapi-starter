from dataclasses import dataclass

from ...domain.entities import Player, Position
from ..ports import PlayerRepository


@dataclass
class AddPlayer:
    repository: PlayerRepository

    async def execute(
        self, *, first_name: str, last_name: str, position: Position, jersey_number: int
    ) -> Player:
        player = Player(
            first_name=first_name,
            last_name=last_name,
            position=position,
            jersey_number=jersey_number,
        )
        await self.repository.add(player)
        return player
