"""ReproCheck API 入口。"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import __version__
from .config import get_settings
from .routers import debug, health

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

app.include_router(health.router)
app.include_router(debug.router)
