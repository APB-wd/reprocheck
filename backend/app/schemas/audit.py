"""3-B AI 输出的严格校验模型。

解析失败、字段越界、枚举非法、数量越界都视为调用失败，不返回半成品。
"""

import json
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

Status = Literal["provided", "partial", "missing", "uncertain"]
Importance = Literal["high", "medium", "low"]


class AuditItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    value: str = ""
    status: Status
    importance: Importance
    sentence_ids: list[str] = Field(min_length=1)
    evidence: str = Field(min_length=1)


class AuditResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    items: list[AuditItem] = Field(min_length=3, max_length=12)
    questions: list[str]
    suggestions: list[str]


class AuditParseError(ValueError):
    """模型输出不是合法 JSON，或不符合约定结构。"""


def parse_audit_json(raw: str) -> AuditResult:
    """严格解析模型输出；任何不符都抛 AuditParseError 并保留原始原因。"""
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise AuditParseError(f"模型输出不是合法 JSON：{exc.msg}（第 {exc.lineno} 行第 {exc.colno} 列）") from exc

    try:
        return AuditResult.model_validate(payload)
    except ValidationError as exc:
        first = exc.errors()[0]
        location = ".".join(str(part) for part in first.get("loc", ())) or "根对象"
        raise AuditParseError(f"模型输出不符合约定结构：{location} {first.get('msg', '')}") from exc
