from dataclasses import replace
from datetime import UTC, datetime
from typing import cast

import pytest

from app.features.players.domain.entities import Player, Position
from app.features.players.domain.exceptions import InvalidPlayer


@pytest.fixture
def player() -> Player:
    return Player(
        first_name=" Luka ", last_name=" Doncic\n", position=Position.PG, jersey_number=77
    )


def test_normalizes_names_and_generates_identity(player: Player) -> None:
    assert (player.first_name, player.last_name) == ("Luka", "Doncic")
    assert player.id.version == 4
    assert player.created_at.tzinfo is UTC


@pytest.mark.parametrize("name", ["", " ", "\t\n", "Lu\x00ka"])
def test_rejects_invalid_names(player: Player, name: str) -> None:
    with pytest.raises(InvalidPlayer):
        replace(player, first_name=name)
    with pytest.raises(InvalidPlayer):
        replace(player, last_name=name)


@pytest.mark.parametrize("number", [-1, 100, True, 2.5])
def test_rejects_invalid_numbers(player: Player, number: object) -> None:
    with pytest.raises(InvalidPlayer):
        replace(player, jersey_number=cast(int, number))


@pytest.mark.parametrize("number", [0, 99])
def test_accepts_jersey_boundaries(player: Player, number: int) -> None:
    assert replace(player, jersey_number=number).jersey_number == number


def test_rejects_invalid_position(player: Player) -> None:
    with pytest.raises(InvalidPlayer):
        replace(player, position=cast(Position, "coach"))


def test_normalizes_timestamp_to_utc(player: Player) -> None:
    date = datetime.fromisoformat("2026-01-01T04:00:00+04:00")
    assert replace(player, created_at=date).created_at == datetime(2026, 1, 1, tzinfo=UTC)
    with pytest.raises(InvalidPlayer):
        replace(player, created_at=datetime(2026, 1, 1))
