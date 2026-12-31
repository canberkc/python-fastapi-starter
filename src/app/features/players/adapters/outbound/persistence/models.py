from datetime import datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, Enum, Index
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.features.players.domain.entities import Position


class PlayerModel(Base):
    __tablename__ = "players"
    __table_args__ = (
        CheckConstraint("jersey_number BETWEEN 0 AND 99", name="ck_players_jersey_number"),
        CheckConstraint("btrim(first_name) <> ''", name="ck_players_first_name"),
        CheckConstraint("btrim(last_name) <> ''", name="ck_players_last_name"),
        Index("ix_players_created_at_id", "created_at", "id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    first_name: Mapped[str]
    last_name: Mapped[str]
    position: Mapped[Position] = mapped_column(
        Enum(Position, native_enum=False, create_constraint=True, name="ck_players_position")
    )
    jersey_number: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
