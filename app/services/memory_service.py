from __future__ import annotations

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.data.orm import ChatMessageORM
from app.models.chat import ChatMessage


class MemoryService:
    async def append(self, db: AsyncSession, user_id: str, role: str, content: str) -> None:
        db.add(ChatMessageORM(user_id=user_id, role=role, content=content))
        await db.commit()

    async def recent(self, db: AsyncSession, user_id: str, limit: int = 12) -> list[ChatMessage]:
        rows = (
            await db.execute(
                select(ChatMessageORM)
                .where(ChatMessageORM.user_id == user_id)
                .order_by(ChatMessageORM.created_at.desc())
                .limit(limit)
            )
        ).scalars()
        msgs = list(rows)
        msgs.reverse()
        return [ChatMessage(role=m.role, content=m.content) for m in msgs]

    async def truncate(self, db: AsyncSession, user_id: str, keep_last: int = 40) -> None:
        rows = (
            await db.execute(
                select(ChatMessageORM.id)
                .where(ChatMessageORM.user_id == user_id)
                .order_by(ChatMessageORM.created_at.desc())
                .offset(keep_last)
            )
        ).all()
        ids = [r[0] for r in rows]
        if not ids:
            return
        await db.execute(delete(ChatMessageORM).where(ChatMessageORM.id.in_(ids)))
        await db.commit()


memory_service = MemoryService()

