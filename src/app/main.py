from fastapi import FastAPI

from .api import health
from .api.exceptions import register_exception_handlers
from .api.router import router
from .bootstrap import build_app
from .core.config import Settings


def create_app(settings: Settings | None = None) -> FastAPI:
    app = build_app(settings or Settings())
    register_exception_handlers(app)
    app.include_router(health.router)
    app.include_router(router)
    return app


app = create_app()
