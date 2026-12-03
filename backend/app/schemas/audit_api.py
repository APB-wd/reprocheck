"""POST /api/audit 与详情接口的请求、响应模型。"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .audit import AuditItem

DomainLabel = Literal["材料科学", "计算机科学", "物理实验", "其他"]


class AuditRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=200)
    domain: DomainLabel
    caption: str = Field(min_length=1, max_length=8000)
    method: str = Field(default="", max_length=8000)

    @field_validator("title", "caption", "method", mode="before")
    @classmethod
    def strip_text(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip()
        return value


class AuditCreated(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: int
    prompt_version: str
    items: list[AuditItem]
    questions: list[str]
    suggestions: list[str]


class AuditDetail(BaseModel):
    """历史报告完整还原：原文、条目与证据、问题、评分。"""

    model_config = ConfigDict(extra="forbid")

    id: int
    title: str
    domain: str
    created_at: datetime
    model_name: str
    prompt_version: str
    caption: str
    method: str
    items: list[AuditItem]
    questions: list[str]
    suggestions: list[str]
    score: dict[str, object] | None = None
