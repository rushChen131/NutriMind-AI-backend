from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.favorites import router as favorites_router
from app.api.recipes import router as recipes_router
from app.core.settings import settings
from app.api.chat import router as chat_router
from app.api.users import router as users_router
from app.data.migrate import init_db


def create_app() -> FastAPI:
    app = FastAPI(title="AI Recipe Chat API", version="1.0.0")

    # For mini-program dev proxy; keep permissive in dev.
    allow_origins = ["*"] if settings.app_env == "dev" else []
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allow_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/healthz")
    async def healthz() -> dict:
        return {"ok": True, "env": settings.app_env}

    app.include_router(chat_router)
    app.include_router(users_router)
    app.include_router(favorites_router)
    app.include_router(recipes_router)

    @app.on_event("startup")
    async def _startup() -> None:
        await init_db()

    return app


app = create_app()

