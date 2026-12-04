"""6-A 历史列表：返回最近 20 条审计摘要，不载入完整结果。"""

import json
from datetime import timezone

from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import AuditRecord
from ..schemas.audit import AuditResult
from ..schemas.audit_api import HistoryItem
from .scoring import score_items

HISTORY_LIMIT = 20


def _record_total(record: AuditRecord) -> float | None:
    """优先读 score_json；旧记录按 result_json 实时计算。"""
    if record.score_json:
        try:
            data = json.loads(record.score_json)
        except json.JSONDecodeError:
            return None
        if isinstance(data, dict):
            total = data.get("total")
            if isinstance(total, (int, float)) and not isinstance(total, bool):
                return float(total)
        return None

    try:
        result = AuditResult.model_validate_json(record.result_json)
    except ValidationError:
        return None
    return score_items(result.items).total


def list_history(db: Session, limit: int = HISTORY_LIMIT) -> list[HistoryItem]:
    records = db.scalars(
        select(AuditRecord)
        .order_by(AuditRecord.created_at.desc(), AuditRecord.id.desc())
        .limit(limit)
    ).all()

    return [
        HistoryItem(
            id=record.id,
            title=record.title,
            domain=record.domain,
            total=_record_total(record),
            created_at=record.created_at.replace(tzinfo=timezone.utc),
        )
        for record in records
    ]
