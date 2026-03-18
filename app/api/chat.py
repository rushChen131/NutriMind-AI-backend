from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.data.db import get_db
from app.models import ChatRequest, ChatResponse
from app.services.chat_service import chat_service

router = APIRouter(prefix="", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, db: AsyncSession = Depends(get_db)) -> ChatResponse:
    return await chat_service.chat(db, user_id=req.user_id, message=req.message)

