default:
    @just --list

# Install dependencies without changing an existing .env
setup:
    test -f .env || cp .env.example .env
    uv sync --locked

# Start a local development server
dev:
    uv run --locked uvicorn app.main:app --reload --reload-dir src

# Start PostgreSQL and wait for connections
db:
    docker compose up -d --wait db

# Apply all pending migrations
migrate:
    uv run --locked alembic upgrade head

# Compare the database schema with the registered models
migration message:
    uv run --locked alembic revision --autogenerate -m {{quote(message)}}

# Revert one migration
rollback:
    uv run --locked alembic downgrade -1

# Run the complete test suite
test:
    uv run --locked pytest

# Run without a database
test-unit:
    uv run --locked pytest tests/unit

# Exercise persistence against PostgreSQL
test-integration:
    uv run --locked pytest tests/integration

# Check code for lint errors
lint:
    uv run --locked ruff check .

# Apply safe fixes and format code
format:
    uv run --locked ruff check --fix-only .
    uv run --locked ruff format .

# Check static types
typecheck:
    uv run --locked mypy

# Run all quality checks
check: lint
    uv run --locked ruff format --check .
    just typecheck
    just test

# Build the application image
build:
    docker compose build api

# Start the stack and wait until the API is ready
up:
    docker compose up --build --wait

# Stop the stack and keep PostgreSQL data
down:
    docker compose down

# Follow API logs
logs:
    docker compose logs -f api

# Start Compose and exercise the live API
smoke: up
    uv run --locked python tests/smoke.py "http://$(docker compose port api 8000)"
