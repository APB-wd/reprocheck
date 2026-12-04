"""5-C 作者追问：基于 missing/partial 条目规则式生成并持久化，不调用模型。

每个问题必须绑定条目名与原文证据；证据为空的条目不生成。
生成结果写入 audit_records.questions_json：
{"round": n, "items": [{item_name, status, evidence, sentence_ids, question}]}
"""

import json
import logging

from pydantic import ValidationError
from sqlalchemy.orm import Session

from ..models import AuditRecord
from ..schemas.audit import AuditItem, AuditResult
from ..schemas.questions import BoundQuestion, QuestionsResponse
from .audit_runner import AuditCorrupt, AuditNotFound

logger = logging.getLogger(__name__)

MAX_QUESTIONS = 5
IMPORTANCE_ORDER: dict[str, int] = {"high": 0, "medium": 1, "low": 2}
QUESTION_STATUSES = ("missing", "partial")

TEMPLATES: dict[str, tuple[str, ...]] = {
    "missing": (
        "「{name}」在输入材料中没有给出，请问作者能否补充具体取值或条件？",
        "关于「{name}」，原文缺少明确说明，能否补充对应参数及其单位？",
        "请作者补充「{name}」的具体设置，并说明它在实验中的位置。",
    ),
    "partial": (
        "「{name}」只提供了部分信息，请问完整的取值或范围是什么？",
        "关于「{name}」，还缺少哪些关键细节，能否补充完整？",
        "请作者补全「{name}」的取值，并标注对应的实验段落。",
    ),
}

FORBIDDEN_PHRASES = ("复现成功率", "能否复现")


def generate_questions(items: list[AuditItem], round_no: int = 0) -> list[BoundQuestion]:
    """按重要度优先挑选最多 5 条 missing/partial，并套用对应轮次的措辞。"""
    eligible = [
        (index, item)
        for index, item in enumerate(items)
        if item.status in QUESTION_STATUSES and item.evidence.strip()
    ]
    eligible.sort(key=lambda pair: (IMPORTANCE_ORDER[pair[1].importance], pair[0]))

    questions: list[BoundQuestion] = []
    for _, item in eligible[:MAX_QUESTIONS]:
        templates = TEMPLATES[item.status]
        text = templates[round_no % len(templates)].format(name=item.name)
        questions.append(
            BoundQuestion(
                item_name=item.name,
                status=item.status,
                evidence=item.evidence,
                sentence_ids=item.sentence_ids,
                question=text,
            )
        )
    return questions


def _record_or_error(db: Session, audit_id: int) -> AuditRecord:
    record = db.get(AuditRecord, audit_id)
    if record is None:
        raise AuditNotFound(f"审计记录不存在（id={audit_id}）。")
    return record


def _load_result(record: AuditRecord) -> AuditResult:
    try:
        return AuditResult.model_validate_json(record.result_json)
    except ValidationError as exc:
        raise AuditCorrupt(f"审计记录数据损坏（id={record.id}）。") from exc


def _read_stored(record: AuditRecord) -> QuestionsResponse | None:
    """读取 5-C 新格式；旧版字符串数组或损坏内容返回 None，触发重新生成。"""
    if not record.questions_json:
        return None
    try:
        payload = json.loads(record.questions_json)
    except json.JSONDecodeError:
        return None
    if not isinstance(payload, dict):
        return None

    round_no = payload.get("round")
    raw_items = payload.get("items")
    if not isinstance(round_no, int) or round_no < 0 or not isinstance(raw_items, list):
        return None

    try:
        items = [BoundQuestion.model_validate(item) for item in raw_items]
    except ValidationError:
        return None
    return QuestionsResponse(audit_id=record.id, round=round_no, items=items)


def _save(db: Session, record: AuditRecord, response: QuestionsResponse) -> None:
    record.questions_json = json.dumps(
        {"round": response.round, "items": [item.model_dump() for item in response.items]},
        ensure_ascii=False,
    )
    db.commit()


def get_questions(db: Session, audit_id: int) -> QuestionsResponse:
    """返回已生成的问题；旧格式或首次访问时按 round=0 生成并落库。"""
    record = _record_or_error(db, audit_id)
    stored = _read_stored(record)
    if stored is not None:
        return stored

    result = _load_result(record)
    response = QuestionsResponse(
        audit_id=audit_id,
        round=0,
        items=generate_questions(result.items, 0),
    )
    _save(db, record, response)
    logger.info("追问已生成 id=%s round=0 count=%s", audit_id, len(response.items))
    return response


def generate_questions_at(db: Session, audit_id: int, round_no: int) -> QuestionsResponse:
    """按指定轮次生成并落库（POST /questions）。"""
    record = _record_or_error(db, audit_id)
    result = _load_result(record)
    response = QuestionsResponse(
        audit_id=audit_id,
        round=round_no,
        items=generate_questions(result.items, round_no),
    )
    _save(db, record, response)
    logger.info("追问已生成 id=%s round=%s count=%s", audit_id, round_no, len(response.items))
    return response


def regenerate_questions(db: Session, audit_id: int) -> QuestionsResponse:
    """轮次 +1 重新生成，保证与上一次措辞不同。"""
    current = get_questions(db, audit_id)
    return generate_questions_at(db, audit_id, current.round + 1)
