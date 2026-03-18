from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.data.db import get_db
from app.models.user import UpsertUserProfileRequest, UserProfile
from app.services.user_service import user_service

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/{user_id}/profile", response_model=UserProfile)
async def get_profile(user_id: str, db: AsyncSession = Depends(get_db)) -> UserProfile:
    profile = await user_service.get_profile(db, user_id)
    return UserProfile(user_id=user_id, profile=profile)


@router.post("/{user_id}/profile", response_model=UserProfile)
async def upsert_profile(
    user_id: str, req: UpsertUserProfileRequest, db: AsyncSession = Depends(get_db)
) -> UserProfile:
    profile = await user_service.upsert_profile(db, user_id, req.profile)
    return UserProfile(user_id=user_id, profile=profile)

