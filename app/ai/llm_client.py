from __future__ import annotations

from openai import AsyncOpenAI

from app.core.settings import settings


def get_async_openai_client() -> AsyncOpenAI:
    return AsyncOpenAI(base_url=settings.openai_base_url, api_key=settings.openai_api_key)

