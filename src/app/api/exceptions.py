from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.features.players.domain.exceptions import InvalidPagination, InvalidPlayer, PlayerNotFound


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(PlayerNotFound)
    async def not_found(request: Request, exc: PlayerNotFound) -> JSONResponse:
        return JSONResponse({"detail": str(exc)}, status_code=status.HTTP_404_NOT_FOUND)

    @app.exception_handler(InvalidPlayer)
    @app.exception_handler(InvalidPagination)
    async def invalid_input(request: Request, exc: ValueError) -> JSONResponse:
        return JSONResponse({"detail": str(exc)}, status_code=422)
