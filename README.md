# FastAPI starter

A Python 3.14 service organized by business feature. The basketball players example
connects FastAPI routes to pure Python use cases and an async SQLAlchemy repository
backed by PostgreSQL.

## Quick start

Install [Just](https://just.systems/) and Docker with the Compose plugin and BuildKit.
Start Docker, then run this from the repository root.

```sh
just up
```

Open [Swagger UI](http://127.0.0.1:8000/docs) or check
[readiness](http://127.0.0.1:8000/health/ready). Compose builds a non-root API
image, waits for PostgreSQL, runs Alembic in a one-shot container and starts
Uvicorn on port 8000. The command returns when the API is healthy. An exited
`migrate` container with status 0 is expected. Use `just logs` for the API,
`docker compose logs migrate` for migration errors and `just down` to stop
the stack while keeping the database volume.

### Local development

Install [uv](https://docs.astral.sh/uv/) as well. The project pins Python 3.14
in `.python-version` and uv can install it during setup. If the full stack is
already running, use `just down` first to free port 8000.

```sh
just setup
just db
just migrate
just dev
```

Only PostgreSQL runs in Docker in this workflow. Uvicorn reloads when files
under `src/` change. Run `just check` in a second terminal.

## Try the API

```sh
base=http://127.0.0.1:8000
curl -i "$base/health"
curl -i "$base/health/ready"

curl -i -X POST "$base/api/v1/players" \
  -H 'Content-Type: application/json' \
  -d '{"first_name":"Luka","last_name":"Doncic","position":"PG","jersey_number":77}'

curl -i "$base/api/v1/players?limit=20&offset=0"

# Replace the example UUID with the id returned by POST.
player_id=d3dd61c8-3602-4c80-a735-245cb1d34690
curl -i -X DELETE "$base/api/v1/players/$player_id"
```

| Request | Result |
| --- | --- |
| `GET /health` | 200 while the process can respond, even if PostgreSQL is down |
| `GET /health/ready` | 200 on a successful database query, 503 on failure |
| `POST /api/v1/players` | 201 with the player, generated UUID and UTC creation time |
| `GET /api/v1/players` | 200 with `items`, `total`, `limit` and `offset` |
| `DELETE /api/v1/players/{player_id}` | 204 with an empty body, or 404 for an unknown UUID |

Names are trimmed and must contain text. Positions are `PG`, `SG`, `SF`, `PF`
or `C`. Jersey numbers are integers from 0 to 99. Duplicate names and numbers
are allowed. Invalid inputs return 422.

Lists sort by creation time descending, then UUID descending. The default limit
is 20, the supported range is 1–100 and the offset starts at 0. The total counts
all players even when the requested page is empty.

## Architecture

```mermaid
flowchart LR
    HTTP[FastAPI router] --> UC[Use cases]
    UC --> Domain[Player and business rules]
    UC --> Port[PlayerRepository protocol]
    Repo[SQLAlchemy repository] -. implements .-> Port
    Repo --> Domain
    Repo --> DB[(PostgreSQL)]
    Wiring[Bootstrap and dependencies] --> HTTP
    Wiring --> UC
    Wiring --> Repo
```

Start at [main.py](src/app/main.py) for application assembly and
[bootstrap.py](src/app/bootstrap.py) for lifespan and request transactions.
Shared configuration, logging and the database engine live in `src/app/core`.
The [players feature](src/app/features/players) owns four pieces.

- **Domain** defines immutable dataclasses, validation and exceptions.
- **Application** defines the repository protocol and constructor-injected use
  cases. Each exposes one async `execute()` method. Keep both inner layers
  independent of FastAPI, Pydantic and SQLAlchemy.
- **Inbound HTTP adapter** validates and serializes with Pydantic, declares
  routes and wires use cases via FastAPI dependencies. Shared exception
  handlers in `src/app/api/exceptions.py` translate domain failures.
- **Outbound persistence adapter** maps between ORM rows and domain objects.
  Repositories can flush changes. The request dependency owns the transaction,
  commits before the response is sent and rolls back on failure. The engine
  pool is disposed at shutdown.

## Configuration and migrations

`just setup` copies [.env.example](.env.example) to `.env` if missing.
Environment variables override the file. Compose also works without it.

| Variable | Local default | Purpose |
| --- | --- | --- |
| `APP_NAME` | `FastAPI Starter` | OpenAPI title |
| `LOG_LEVEL` | `INFO` | Application log level |
| `POSTGRES_HOST` | `127.0.0.1` | Host for local Python and Alembic |
| `POSTGRES_PORT` | `5432` | Local database port and Compose host binding |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | `starter` each | Local credentials and database |
| `API_PORT` | `8000` | Published Compose API port |

Compose uses `db:5432` inside its network. Host ports bind to loopback.
The starter credentials are for local use only. Set new credentials before
initializing a volume. Changing the environment later leaves existing database
roles and data intact. Keep secrets out of Git and the image.

Alembic owns the schema. After changing a model, make sure its module is
imported in [migrations/env.py](migrations/env.py). Start with a database
at the current migration head, then run the following.

```sh
just migration "describe the schema change"
# Review upgrade() and downgrade() in migrations/versions/ before applying.
just format
just migrate
uv run --locked alembic check
```

Review generated migrations for destructive changes and constraints. Use
`just rollback` to revert one revision when safe. The initial downgrade drops
the players table and all its data.

## Copy and extend

### Start a new repository

1. Copy the tracked files into a new directory. For example, from a committed
   checkout, run `mkdir ../league-api && git archive HEAD | tar -x -C ../league-api`.
2. Run `cd ../league-api && git init`. Update the project name, description and
   authors in `pyproject.toml`, the title in this README and `APP_NAME` in
   `.env.example` and the Compose defaults. Keep `app` as the import package.
3. Run `uv lock` after renaming the distribution. Commit the updated lockfile.
   Stop the original stack or choose different host ports in the copy.
4. Run `just up` for the complete stack or follow the local development steps.

### Remove the basketball example

1. Remove the players import and router registration in `src/app/api/router.py`,
   its imports and handlers in `src/app/api/exceptions.py`, and the model
   import in `migrations/env.py`. If no handlers remain, remove the registration
   call and import from `src/app/main.py` as well.
2. Delete `src/app/features/players` and the `players` directories under
   `tests/unit`, `tests/integration` and `tests/api`. Remove the player lifecycle
   from `tests/smoke.py`. Keep the health checks.
3. For a fresh, unpublished copy with an empty database, remove the initial
   players revision before running any migrations. Keep `migrations/versions/`
   available for future revisions. For a database that has applied the
   migration, keep its history, back up needed data and generate a new
   `just migration "remove players"` revision. Review the drop before applying.
4. Update the API examples, then run `just migrate` and `just check`.

### Add a teams feature

1. Create `src/app/features/teams/` with the same package layout as players.
   Define a `Team` dataclass and its rules in `domain/entities.py`.
2. Define a `TeamRepository` protocol in `application/ports.py` with methods
   required by the use cases. Implement `AddTeam.execute()` and test it with
   an in-memory repository.
3. Add a `TeamModel` subclass of `app.core.database.Base` and a SQLAlchemy
   repository in `adapters/outbound/persistence/`. Map rows explicitly.
4. Define HTTP schemas and a router with prefix `/teams` in
   `adapters/inbound/http/`. In `dependencies.py`, inject `DatabaseSession`
   into the repository provider and pass the repository to the use cases.
5. Include the router in `src/app/api/router.py` to expose `/api/v1/teams`.
   Map any new domain exceptions in `src/app/api/exceptions.py`.
6. Import the teams models in `migrations/env.py`. Run
   `just migration "create teams"`, review the revision and run `just migrate`.
7. Add persistence and API tests under the corresponding `teams/` test
   directories. Run `just check` and verify the endpoints in `/docs`.

## Testing and commands

Unit tests run offline with an in-memory fake. Integration and HTTPX API tests
use the configured PostgreSQL server. The test role needs access to the
`postgres` maintenance database and permission to create databases. The local
Compose role has these permissions. Each run creates a unique
`starter_test_<uuid>` database, applies migrations from scratch, clears rows
between tests and drops the test database at teardown.

`just smoke` separately exercises the running Compose stack over HTTP. It
creates one player and deletes that player after checking the list. It requires
uv on the host and leaves the stack running.

| Command | Purpose |
| --- | --- |
| `just` | List recipes |
| `just setup`, `just db`, `just dev` | Install locked dependencies, start PostgreSQL, run with reload |
| `just migrate`, `just migration "message"`, `just rollback` | Apply, generate or revert a migration |
| `just test-unit` | Run domain and use-case tests without Docker |
| `just test-integration` | Run repository tests against PostgreSQL |
| `just test` | Run unit, integration and API tests |
| `just lint`, `just format`, `just typecheck` | Check Ruff rules, fix and format, run strict mypy |
| `just check` | Check lint, formatting, types and all pytest tests |
| `just build`, `just up`, `just smoke` | Build the image, start the stack or start and smoke-test it |
| `just logs`, `just down` | Follow API logs or stop the stack and preserve data |
