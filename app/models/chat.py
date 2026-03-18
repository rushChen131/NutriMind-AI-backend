from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class Recipe(BaseModel):
    id: str
    name: str
    time: int = Field(ge=0, description="Minutes")
    calories: int = Field(ge=0)
    tags: list[str] = Field(default_factory=list)
    reason: str | None = None


class ChatRequest(BaseModel):
    user_id: str
    message: str


class ChatResponse(BaseModel):
    reply: str
    recipes: list[Recipe] = Field(default_factory=list)


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str

