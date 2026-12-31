from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest
from httpx import AsyncClient

PLAYERS = "/api/v1/players"
PLAYER = {"first_name": "Luka", "last_name": "Doncic", "position": "PG", "jersey_number": 77}


async def test_lifecycle(client: AsyncClient) -> None:
    empty = {"items": [], "total": 0, "limit": 20, "offset": 0}
    response = await client.get(PLAYERS)
    assert response.status_code == 200
    assert response.json() == empty

    response = await client.post(PLAYERS, json=PLAYER | {"first_name": "  Luka "})
    assert response.status_code == 201
    player = response.json()
    assert player == PLAYER | {"id": player["id"], "created_at": player["created_at"]}
    assert UUID(player["id"]).version == 4
    assert datetime.fromisoformat(player["created_at"]).tzinfo is UTC
    assert (await client.get(PLAYERS)).json() == empty | {"items": [player], "total": 1}

    url = f"{PLAYERS}/{player['id']}"
    response = await client.delete(url)
    assert response.status_code == 204
    assert response.content == b""
    assert (await client.get(PLAYERS)).json() == empty


async def test_unknown_and_malformed_ids(client: AsyncClient) -> None:
    player_id = uuid4()
    response = await client.delete(f"{PLAYERS}/{player_id}")
    assert response.status_code == 404
    assert str(player_id) in response.json()["detail"]
    assert (await client.delete(f"{PLAYERS}/invalid")).status_code == 422


@pytest.mark.parametrize(
    "invalid",
    [
        {"first_name": "  "},
        {"last_name": "\t"},
        {"position": "G"},
        {"jersey_number": -1},
        {"jersey_number": 100},
        {"jersey_number": 1.5},
        {"jersey_number": True},
        {"jersey_number": "77"},
        {"id": str(uuid4())},
    ],
)
async def test_invalid_input(client: AsyncClient, invalid: dict[str, object]) -> None:
    response = await client.post(PLAYERS, json=PLAYER | invalid)
    assert response.status_code == 422
    assert (await client.get(PLAYERS)).json()["total"] == 0


async def test_domain_validation_error(client: AsyncClient) -> None:
    response = await client.post(PLAYERS, json=PLAYER | {"last_name": "Do\x00ncic"})
    assert response.status_code == 422
    assert "last_name" in response.json()["detail"]


async def test_duplicates_and_pagination(client: AsyncClient) -> None:
    first = (await client.post(PLAYERS, json=PLAYER)).json()
    second = (await client.post(PLAYERS, json=PLAYER)).json()
    assert first["id"] != second["id"]
    page = await client.get(PLAYERS, params={"limit": 1, "offset": 1})
    assert page.json() == {"items": [first], "total": 2, "limit": 1, "offset": 1}
    page = await client.get(PLAYERS, params={"limit": 100})
    assert page.json()["items"] == [second, first]


@pytest.mark.parametrize(
    "query", ["limit=0", "limit=101", "offset=-1", "offset=9223372036854775808"]
)
async def test_invalid_pagination(client: AsyncClient, query: str) -> None:
    assert (await client.get(f"{PLAYERS}?{query}")).status_code == 422
