from __future__ import annotations

from app.data.db import engine
from app.data.orm import Base


async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

