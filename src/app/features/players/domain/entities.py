from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from .exceptions import InvalidPlayer


class Position(StrEnum):
    PG = "PG"
    SG = "SG"
    SF = "SF"
    PF = "PF"
    C = "C"


def _clean_name(name: str, field_name: str) -> str:
    if not isinstance(name, str) or not name.strip() or "\x00" in name:
        raise InvalidPlayer(f"{field_name} must be a non-empty name without null characters")
    return name.strip()


@dataclass(frozen=True, slots=True, kw_only=True)
class Player:
    first_name: str
    last_name: str
    position: Position
    jersey_number: int
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        object.__setattr__(self, "first_name", _clean_name(self.first_name, "first_name"))
        object.__setattr__(self, "last_name", _clean_name(self.last_name, "last_name"))

        if not isinstance(self.position, Position):
            raise InvalidPlayer("position must be PG, SG, SF, PF or C")
        if type(self.jersey_number) is not int or not 0 <= self.jersey_number <= 99:
            raise InvalidPlayer("jersey_number must be an integer from 0 to 99")
        if self.created_at.utcoffset() is None:
            raise InvalidPlayer("created_at must include a time zone")
        object.__setattr__(self, "created_at", self.created_at.astimezone(UTC))
