from __future__ import annotations

from pydantic import BaseModel, Field


class UserProfile(BaseModel):
    user_id: str
    # free-form JSON-ish map
    profile: dict = Field(default_factory=dict)


class UpsertUserProfileRequest(BaseModel):
    profile: dict = Field(default_factory=dict)

