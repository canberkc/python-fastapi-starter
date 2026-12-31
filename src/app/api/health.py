import asyncio
import logging

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import text

from app.bootstrap import DatabaseSession

router = APIRouter(tags=["health"])
logger = logging.getLogger(__name__)


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/health/ready", responses={503: {"description": "Database unavailable"}})
async def ready(session: DatabaseSession) -> dict[str, str]:
    try:
        async with asyncio.timeout(3):
            await session.execute(text("SELECT 1"))
    except Exception as exc:
        # Connection failures can come from the driver, SQLAlchemy or the network.
        logger.warning("Readiness query failed: %s", type(exc).__name__)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Database unavailable"
        ) from exc
    return {"status": "ready"}
