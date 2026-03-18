from __future__ import annotations

import json
import re
from typing import Any


_JSON_BLOCK_RE = re.compile(r"\{[\s\S]*\}", re.MULTILINE)


def extract_json_object(text: str) -> dict[str, Any]:
    """
    Extract the first JSON object found in text.
    Raises ValueError if none is found or parsing fails.
    """
    match = _JSON_BLOCK_RE.search(text)
    if not match:
        raise ValueError("No JSON object found in LLM output")
    raw = match.group(0)
    return json.loads(raw)

