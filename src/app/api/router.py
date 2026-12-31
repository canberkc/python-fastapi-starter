from fastapi import APIRouter

from app.features.players.adapters.inbound.http.router import router as players_router

router = APIRouter(prefix="/api/v1")
router.include_router(players_router)
