from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.data.db import get_db
from app.services.favorite_service import favorite_service

router = APIRouter(prefix="/users/{user_id}/favorites", tags=["favorites"])


class FavoriteItem(BaseModel):
    recipe_id: str


class FavoritesResponse(BaseModel):
    recipe_ids: list[str]


@router.get("", response_model=FavoritesResponse)
async def list_favorites(user_id: str, db: AsyncSession = Depends(get_db)) -> FavoritesResponse:
    ids = await favorite_service.list_favorites(db, user_id)
    return FavoritesResponse(recipe_ids=ids)


@router.post("", response_model=FavoritesResponse)
async def add_favorite(user_id: str, item: FavoriteItem, db: AsyncSession = Depends(get_db)) -> FavoritesResponse:
    await favorite_service.add_favorite(db, user_id, item.recipe_id)
    ids = await favorite_service.list_favorites(db, user_id)
    return FavoritesResponse(recipe_ids=ids)


@router.delete("/{recipe_id}", response_model=FavoritesResponse)
async def remove_favorite(
    user_id: str, recipe_id: str, db: AsyncSession = Depends(get_db)
) -> FavoritesResponse:
    await favorite_service.remove_favorite(db, user_id, recipe_id)
    ids = await favorite_service.list_favorites(db, user_id)
    return FavoritesResponse(recipe_ids=ids)

