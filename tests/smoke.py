"""Live Compose check. Run with just smoke, separately from the isolated pytest suite."""

import sys

import httpx


def smoke(base_url: str) -> None:
    with httpx.Client(base_url=base_url, timeout=5) as client:
        for path in ("/health", "/health/ready", "/docs"):
            assert client.get(path).status_code == 200, path

        players = "/api/v1/players"
        body = {"first_name": "Luka", "last_name": "Doncic", "position": "PG", "jersey_number": 77}
        response = client.post(players, json=body)
        assert response.status_code == 201, response.text
        player = response.json()
        url = f"{players}/{player['id']}"
        try:
            page = client.get(players).raise_for_status().json()
            assert player in page["items"]
        finally:
            deleted = client.delete(url)
            assert deleted.status_code == 204 and not deleted.content
        assert client.delete(url).status_code == 404
        print("Health checks and player lifecycle passed.")


if __name__ == "__main__":
    smoke(sys.argv[1])
