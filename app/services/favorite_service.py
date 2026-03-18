from __future__ import annotations

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.data.orm import FavoriteORM


class FavoriteService:
    async def list_favorites(self, db: AsyncSession, user_id: str) -> list[str]:
        rows = (await db.execute(select(FavoriteORM.recipe_id).where(FavoriteORM.user_id == user_id))).all()
        return [r[0] for r in rows]

    async def add_favorite(self, db: AsyncSession, user_id: str, recipe_id: str) -> None:
        db.add(FavoriteORM(user_id=user_id, recipe_id=recipe_id))
        try:
            await db.commit()
        except Exception:
            await db.rollback()

    async def remove_favorite(self, db: AsyncSession, user_id: str, recipe_id: str) -> None:
        await db.execute(
            delete(FavoriteORM).where(FavoriteORM.user_id == user_id, FavoriteORM.recipe_id == recipe_id)
        )
        await db.commit()


favorite_service = FavoriteService()

