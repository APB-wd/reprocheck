"""大模型调用封装（OpenAI 兼容 /chat/completions）。

原则：只使用环境变量中的密钥；调用失败一律抛出异常，不做任何降级伪造。
本轮未挂载任何业务路由，后续阶段由 services 层调用。
"""

import time

import httpx

from ..config import get_settings


class LLMNotConfigured(RuntimeError):
    """后端未配置密钥，未发起真实调用。"""


class LLMCallError(RuntimeError):
    """真实调用已发起但失败。"""


async def ping_llm() -> dict:
    """发起一次最小真实调用，用于验证密钥与网络链路。"""
    settings = get_settings()
    if not settings.llm_configured:
        raise LLMNotConfigured("后端未配置 LLM_API_KEY，本次未发起真实调用。")

    url = f"{settings.llm_api_base.rstrip('/')}/chat/completions"
    payload = {
        "model": settings.llm_model,
        "messages": [
            {"role": "system", "content": "You are a connectivity probe. Reply with exactly one word: pong"},
            {"role": "user", "content": "ping"},
        ],
        "max_tokens": 8,
        "temperature": 0,
        "stream": False,
    }

    started = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=settings.llm_timeout_seconds) as client:
            response = await client.post(
                url,
                json=payload,
                headers={"Authorization": f"Bearer {settings.llm_api_key}"},
            )
    except httpx.HTTPError as exc:
        raise LLMCallError(f"网络请求失败：{exc.__class__.__name__}") from exc

    latency_ms = int((time.perf_counter() - started) * 1000)

    if response.status_code >= 400:
        raise LLMCallError(f"模型服务返回 HTTP {response.status_code}：{response.text[:200]}")

    try:
        content = response.json()["choices"][0]["message"]["content"] or ""
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise LLMCallError("模型返回结构不符合 OpenAI 兼容格式。") from exc

    return {
        "ok": True,
        "model": settings.llm_model,
        "latency_ms": latency_ms,
        "reply": content.strip()[:80],
    }
