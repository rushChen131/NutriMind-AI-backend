from __future__ import annotations

import re

from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.chat_ai import generate_chat_reply
from app.models.chat import ChatResponse, Recipe
from app.services.memory_service import memory_service
from app.services.user_service import user_service


_DISLIKE_RE = re.compile(r"(不吃|不要|忌口)([^，。,.\n]{1,20})")
_GOAL_RE = re.compile(r"(减脂|增肌|控糖|低脂|低卡|高蛋白)")
_TIME_RE = re.compile(r"(\d{1,3})\s*分钟")


def _profile_to_text(profile: dict) -> str:
    if not profile:
        return ""
    parts: list[str] = []
    if "goal" in profile:
        parts.append(f"目标:{profile['goal']}")
    if "dislikes" in profile and profile["dislikes"]:
        parts.append("忌口:" + ",".join(profile["dislikes"]))
    if "max_time" in profile:
        parts.append(f"时间<= {profile['max_time']} 分钟")
    return "；".join(parts)


def _update_profile_from_message(profile: dict, message: str) -> dict:
    p = dict(profile or {})
    dislikes = set(p.get("dislikes") or [])

    for m in _DISLIKE_RE.finditer(message):
        item = m.group(2).strip()
        if item:
            dislikes.add(item)
    if dislikes:
        p["dislikes"] = sorted(dislikes)

    g = _GOAL_RE.search(message)
    if g:
        p["goal"] = g.group(1)

    t = _TIME_RE.search(message)
    if t:
        try:
            p["max_time"] = int(t.group(1))
        except Exception:
            pass

    return p


class ChatService:
    async def chat(self, db: AsyncSession, user_id: str, message: str) -> ChatResponse:
        profile = await user_service.get_profile(db, user_id)
        new_profile = _update_profile_from_message(profile, message)
        if new_profile != profile:
            await user_service.upsert_profile(db, user_id, new_profile)

        profile_text = _profile_to_text(new_profile)

        # Persist user message first (multi-turn)
        await memory_service.append(db, user_id, "user", message)

        out = await generate_chat_reply(query=message, profile=profile_text)

        # Persist assistant reply
        await memory_service.append(db, user_id, "assistant", out.reply)
        await memory_service.truncate(db, user_id, keep_last=60)

        return ChatResponse(
            reply=out.reply,
            recipes=[
                Recipe(
                    id=r.id,
                    name=r.name,
                    time=r.time,
                    calories=r.calories,
                    tags=r.tags,
                    reason=r.reason,
                )
                for r in out.recipes
            ],
        )


chat_service = ChatService()

