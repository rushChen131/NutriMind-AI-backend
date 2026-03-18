from __future__ import annotations

import json
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.data.orm import UserProfileORM


class UserService:
    async def get_profile(self, db: AsyncSession, user_id: str) -> dict:
        row = await db.scalar(select(UserProfileORM).where(UserProfileORM.user_id == user_id))
        if not row:
            return {}
        try:
            return json.loads(row.profile_json or "{}")
        except Exception:
            return {}

    async def upsert_profile(self, db: AsyncSession, user_id: str, profile: dict) -> dict:
        row = await db.scalar(select(UserProfileORM).where(UserProfileORM.user_id == user_id))
        payload = json.dumps(profile or {}, ensure_ascii=False)
        if not row:
            row = UserProfileORM(user_id=user_id, profile_json=payload, updated_at=datetime.utcnow())
            db.add(row)
        else:
            row.profile_json = payload
            row.updated_at = datetime.utcnow()
        await db.commit()
        return profile or {}


user_service = UserService()

