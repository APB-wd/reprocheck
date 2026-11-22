"""ReproCheck API 入口。"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from . import __version__
from .config import get_settings
from .db import engine
from .llm import LLMCallError, LLMNotConfigured, ping_llm

settings = get_settings()

app = FastAPI(
    title="ReproCheck API",
    version=__version__,
    description="科研论文图表复现信息审计系统 - 后端服务",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _db_ok() -> bool:
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


@app.get("/")
def root() -> dict:
    return {"service": "reprocheck-api", "version": app.version, "docs": "/docs"}


@app.get("/api/health")
def health() -> dict:
    """基础健康检查：只报告真实探测结果，不猜测。"""
    return {
        "status": "ok",
        "service": "reprocheck-api",
        "version": app.version,
        "env": settings.app_env,
        "db": "ok" if _db_ok() else "error",
        "llm_configured": settings.llm_configured,
        "llm_model": settings.llm_model,
    }


@app.get("/api/health/llm")
async def health_llm() -> dict:
    """发起一次真实的大模型调用；未配置或失败时返回明确错误。"""
    try:
        return await ping_llm()
    except LLMNotConfigured as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except LLMCallError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
