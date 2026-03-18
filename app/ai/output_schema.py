from __future__ import annotations

from pydantic import BaseModel, Field


class LLMRecipe(BaseModel):
    id: str
    name: str
    time: int = Field(ge=0)
    calories: int = Field(ge=0)
    tags: list[str] = Field(default_factory=list)
    reason: str = ""


class LLMChatOutput(BaseModel):
    reply: str
    recipes: list[LLMRecipe] = Field(default_factory=list)


def json_schema() -> dict:
    # Exposed to LLM prompt as a constraint reference
    return LLMChatOutput.model_json_schema()

