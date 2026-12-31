from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.players.domain.entities import Player

from .models import PlayerModel


class SQLAlchemyPlayerRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add(self, player: Player) -> None:
        self.session.add(
            PlayerModel(
                id=player.id,
                first_name=player.first_name,
                last_name=player.last_name,
                position=player.position,
                jersey_number=player.jersey_number,
                created_at=player.created_at,
            )
        )
        await self.session.flush()

    async def list_players(self, *, limit: int, offset: int) -> tuple[list[Player], int]:
        total = await self.session.scalar(select(func.count()).select_from(PlayerModel))
        rows = await self.session.scalars(
            select(PlayerModel)
            .order_by(PlayerModel.created_at.desc(), PlayerModel.id.desc())
            .limit(limit)
            .offset(offset)
        )
        items = [
            Player(
                id=row.id,
                first_name=row.first_name,
                last_name=row.last_name,
                position=row.position,
                jersey_number=row.jersey_number,
                created_at=row.created_at,
            )
            for row in rows
        ]
        return items, total or 0

    async def remove(self, player_id: UUID) -> bool:
        deleted_id = await self.session.scalar(
            delete(PlayerModel).where(PlayerModel.id == player_id).returning(PlayerModel.id)
        )
        return deleted_id is not None
