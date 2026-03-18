from __future__ import annotations

import json

from openai import APIError, RateLimitError

from app.ai.json_parse import extract_json_object
from app.ai.llm_client import get_async_openai_client
from app.ai.output_schema import LLMChatOutput, json_schema
from app.ai.prompts import RAG_PROMPT_TEMPLATE, SYSTEM_PROMPT
from app.ai.rag_service import rag_service
from app.core.settings import settings


def _format_context(items: list) -> str:
    lines: list[str] = []
    for it in items:
        lines.append(
            json.dumps(
                {
                    "id": it.id,
                    "name": it.name,
                    "time": it.time,
                    "calories": it.calories,
                    "tags": it.tags,
                    "doc": it.doc[:400],
                },
                ensure_ascii=False,
            )
        )
    return "\n".join(lines)


async def generate_chat_reply(*, query: str, profile: str) -> LLMChatOutput:
    candidates = rag_service.retrieve(query=query, top_k=8)
    if not candidates:
        return LLMChatOutput(
            reply="我没在知识库里检索到匹配的菜谱。你可以补充：目标（减脂/增肌）、忌口、可用食材、时间要求，我再为你推荐。",
            recipes=[],
        )
    context = _format_context(candidates)

    prompt = RAG_PROMPT_TEMPLATE.format(
        query=query,
        profile=profile or "",
        context=context or "(empty)",
        schema=json.dumps(json_schema(), ensure_ascii=False),
    )

    client = get_async_openai_client()

    async def _call_llm() -> str:
        resp = await client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.4,
        )
        return (resp.choices[0].message.content or "").strip()

    # 失败重试 1 次
    last_err: Exception | None = None
    for _ in range(2):
        try:
            text = await _call_llm()
            payload = extract_json_object(text)
            return LLMChatOutput.model_validate(payload)
        except (ValueError, APIError, RateLimitError) as e:
            last_err = e
            continue

    # fallback：不阻塞前端
    return LLMChatOutput(
        reply="我暂时没能稳定生成结构化推荐，但可以告诉我你的目标（减脂/增肌）、忌口和时间要求，我会再试一次。",
        recipes=[],
    )

