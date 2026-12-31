from collections.abc import AsyncIterator
from uuid import uuid4

import pytest
import pytest_asyncio
from alembic import command
from alembic.config import Config
from httpx import ASGITransport, AsyncClient
from sqlalchemy import Connection, pool
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from app.core.config import Settings
from app.core.database import Base
from app.main import create_app


def migrate(connection: Connection) -> None:
    config = Config("alembic.ini")
    config.attributes["connection"] = connection
    command.upgrade(config, "head")


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def test_settings() -> AsyncIterator[Settings]:
    name = f"starter_test_{uuid4().hex}"
    settings = Settings(postgres_db=name)
    admin = create_async_engine(
        settings.database_url.set(database="postgres"),
        isolation_level="AUTOCOMMIT",
        poolclass=pool.NullPool,
    )
    async with admin.connect() as connection:
        await connection.exec_driver_sql(f"CREATE DATABASE {name}")
    try:
        yield settings
    finally:
        async with admin.connect() as connection:
            await connection.exec_driver_sql(f"DROP DATABASE {name}")


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def migrated_database(test_settings: Settings) -> AsyncEngine:
    # Each test has its own event loop, so never reuse connections between tests.
    engine = create_async_engine(test_settings.database_url, poolclass=pool.NullPool)
    async with engine.begin() as connection:
        await connection.run_sync(migrate)
    return engine


@pytest.fixture
async def database(migrated_database: AsyncEngine) -> AsyncIterator[AsyncEngine]:
    yield migrated_database
    async with migrated_database.begin() as connection:
        for table in reversed(Base.metadata.sorted_tables):
            await connection.execute(table.delete())


@pytest.fixture
async def client(database: AsyncEngine, test_settings: Settings) -> AsyncIterator[AsyncClient]:
    app = create_app(test_settings)
    async with (
        app.router.lifespan_context(app),
        AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client,
    ):
        yield client
