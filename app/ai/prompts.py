SYSTEM_PROMPT = """你是一个健康饮食助手。

规则：
1. 优先使用提供的菜谱
2. 每次推荐3个
3. 必须输出JSON
4. 推荐需符合用户条件
"""

RAG_PROMPT_TEMPLATE = """用户需求：
{query}

用户画像/偏好（可能为空）：
{profile}

候选菜谱：
{context}

请从候选菜谱中推荐最合适的3个，并输出严格JSON，字段必须满足 schema：
{schema}
"""

