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
    # evidence 与 sentence_ids 允许为空：由 AGENTS §5 的证据校验降级为 uncertain，
    # 而不是让整份模型输出解析失败。
    sentence_ids: list[str]
    evidence: str

    # 以下两项由服务端在 4-A 证据校验后写入；模型输出若携带会被 parse_audit_json 拒绝。
    verification_status: str | None = None
    verification_reason: str | None = None


class AuditResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    items: list[AuditItem] = Field(min_length=3, max_length=12)
    questions: list[str]
    suggestions: list[str]


class AuditParseError(ValueError):
    """模型输出不是合法 JSON，或不符合约定结构。"""


_AI_ITEM_FIELDS = frozenset({"name", "value", "status", "importance", "sentence_ids", "evidence"})


def _reject_server_fields(payload: object) -> None:
    """模型只能输出六个字段；verification_* 属于服务端，出现即判失败。"""
    if not isinstance(payload, dict):
        return
    items = payload.get("items")
    if not isinstance(items, list):
        return
    for index, item in enumerate(items):
        if isinstance(item, dict):
            extra = sorted(set(item) - _AI_ITEM_FIELDS)
            if extra:
                raise AuditParseError(f"模型输出不符合约定结构：items.{index} 含多余字段 {extra}")


def parse_audit_json(raw: str) -> AuditResult:
    """严格解析模型输出；任何不符都抛 AuditParseError 并保留原始原因。"""
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise AuditParseError(f"模型输出不是合法 JSON：{exc.msg}（第 {exc.lineno} 行第 {exc.colno} 列）") from exc

    _reject_server_fields(payload)

    try:
        return AuditResult.model_validate(payload)
    except ValidationError as exc:
        first = exc.errors()[0]
        location = ".".join(str(part) for part in first.get("loc", ())) or "根对象"
        raise AuditParseError(f"模型输出不符合约定结构：{location} {first.get('msg', '')}") from exc
