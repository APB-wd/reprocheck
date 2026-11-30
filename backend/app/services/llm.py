"""大模型调用封装（OpenAI 兼容 /chat/completions）。

原则：只使用环境变量中的密钥；调用失败一律抛出异常，不做任何降级伪造。
"""

import httpx

from ..config import get_settings


class LLMNotConfigured(RuntimeError):
    """后端未配置密钥，未发起真实调用。"""


class LLMCallError(RuntimeError):
    """真实调用已发起但失败。"""


async def complete(system_prompt: str, user_prompt: str, temperature: float = 0.0) -> str:
    """发起一次真实 chat/completions 调用，原样返回模型文本。"""
    settings = get_settings()
    if not settings.llm_configured:
        raise LLMNotConfigured("后端未配置 LLM_API_KEY，本次未发起真实调用。")

    url = f"{settings.llm_api_base.rstrip('/')}/chat/completions"
    payload = {
        "model": settings.llm_model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": temperature,
        "stream": False,
    }

    try:
        async with httpx.AsyncClient(timeout=settings.llm_timeout_seconds) as client:
            response = await client.post(
                url,
                json=payload,
                headers={"Authorization": f"Bearer {settings.llm_api_key}"},
            )
    except httpx.HTTPError as exc:
        raise LLMCallError(f"网络请求失败：{exc.__class__.__name__}") from exc

    if response.status_code >= 400:
        raise LLMCallError(f"模型服务返回 HTTP {response.status_code}：{response.text[:200]}")

    try:
        content = response.json()["choices"][0]["message"]["content"] or ""
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise LLMCallError("模型返回结构不符合 OpenAI 兼容格式。") from exc

    return content
