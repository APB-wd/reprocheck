"""6-C 两次审计逐条对比：名称只去空格并统一全角半角，不做模糊匹配。

方向：current 为本次（id），prev 为上次（prev_id）。
- added_closed：上次 missing/partial → 本次 provided
- still_missing：两次都 missing
- newly_missing：上次 provided → 本次 missing
"""

from sqlalchemy.orm import Session

from ..schemas.audit import AuditItem
from ..schemas.audit_api import AuditDetail
from ..schemas.compare import (
    CompareCounts,
    CompareItem,
    CompareResponse,
    DimensionDelta,
    MatchSummary,
    ScoreDelta,
    TotalDelta,
)
from .audit_runner import load_audit
from .scoring import DIMENSIONS

MIN_MATCH_RATIO = 0.5
MIN_MATCHED = 2


def _to_half_width(text: str) -> str:
    chars: list[str] = []
    for char in text:
        code = ord(char)
        if code == 0x3000:
            chars.append(" ")
        elif 0xFF01 <= code <= 0xFF5E:
            chars.append(chr(code - 0xFEE0))
        else:
            chars.append(char)
    return "".join(chars)


def normalize_name(name: str) -> str:
    """只做两步：全角转半角、去空白；不做同义词或模糊匹配。"""
    return "".join(_to_half_width(name).split())


def _number(value: object) -> float | None:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)
    return None


def _score_total(score: dict[str, object] | None) -> float | None:
    if not isinstance(score, dict):
        return None
    return _number(score.get("total"))


def _dimension_scores(score: dict[str, object] | None) -> dict[str, float | None]:
    mapping: dict[str, float | None] = {}
    if not isinstance(score, dict):
        return mapping
    dimensions = score.get("dimensions")
    if not isinstance(dimensions, list):
        return mapping
    for dimension in dimensions:
        if isinstance(dimension, dict) and isinstance(dimension.get("key"), str):
            mapping[dimension["key"]] = _number(dimension.get("score"))
    return mapping


def _delta(current: float | None, prev: float | None) -> float | None:
    if current is None or prev is None:
        return None
    return round(current - prev, 1)


def build_compare_response(
    current_id: int,
    prev_id: int,
    current_items: list[AuditItem],
    prev_items: list[AuditItem],
    current_score: dict[str, object] | None,
    prev_score: dict[str, object] | None,
) -> CompareResponse:
    current_by_name: dict[str, AuditItem] = {}
    for item in current_items:
        current_by_name.setdefault(normalize_name(item.name), item)

    current_names = {normalize_name(item.name) for item in current_items}
    prev_names = {normalize_name(item.name) for item in prev_items}
    matched = len(current_names & prev_names)
    ratio = round(matched / max(len(current_names), 1), 2)
    detail_available = matched >= MIN_MATCHED and ratio >= MIN_MATCH_RATIO

    added_closed: list[CompareItem] = []
    still_missing: list[CompareItem] = []
    newly_missing: list[CompareItem] = []

    for prev_item in prev_items:
        current_item = current_by_name.get(normalize_name(prev_item.name))
        if current_item is None:
            continue

        prev_status = prev_item.status
        current_status = current_item.status
        entry = CompareItem(
            name=current_item.name,
            prev_status=prev_status,
            current_status=current_status,
        )

        if prev_status in ("missing", "partial") and current_status == "provided":
            added_closed.append(entry)
        if prev_status == "missing" and current_status == "missing":
            still_missing.append(entry)
        if prev_status == "provided" and current_status == "missing":
            newly_missing.append(entry)

    current_dims = _dimension_scores(current_score)
    prev_dims = _dimension_scores(prev_score)
    dimensions = [
        DimensionDelta(
            key=key,
            label=label,
            current=current_dims.get(key),
            prev=prev_dims.get(key),
            delta=_delta(current_dims.get(key), prev_dims.get(key)),
        )
        for key, label in DIMENSIONS
    ]

    total = TotalDelta(
        current=_score_total(current_score),
        prev=_score_total(prev_score),
        delta=_delta(_score_total(current_score), _score_total(prev_score)),
    )

    counts = CompareCounts(
        added_closed=len(added_closed),
        still_missing=len(still_missing),
        newly_missing=len(newly_missing),
    )
    note = None
    if not detail_available:
        note = (
            f"两次审计的要素名称匹配率过低（{matched}/{len(current_names)}），"
            "逐条对比不可靠，仅返回分数差与计数。"
        )
        added_closed = []
        still_missing = []
        newly_missing = []

    return CompareResponse(
        current_id=current_id,
        prev_id=prev_id,
        score_delta=ScoreDelta(total=total, dimensions=dimensions),
        detail_available=detail_available,
        match=MatchSummary(
            matched=matched,
            current_total=len(current_names),
            prev_total=len(prev_names),
            ratio=ratio,
        ),
        note=note,
        counts=counts,
        added_closed=added_closed,
        still_missing=still_missing,
        newly_missing=newly_missing,
    )


def compare_audits(db: Session, current_id: int, prev_id: int) -> CompareResponse:
    current: AuditDetail = load_audit(db, current_id)
    previous: AuditDetail = load_audit(db, prev_id)
    return build_compare_response(
        current_id=current_id,
        prev_id=prev_id,
        current_items=current.items,
        prev_items=previous.items,
        current_score=current.score,
        prev_score=previous.score,
    )
