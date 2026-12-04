"""3-C 审计编排：切句 → 组 Prompt → 真实调用 → 提取首个 JSON → 严格校验 → 落库。

解析或校验失败只重试一次（temperature 固定 0）；二次失败整份拒绝，不写库。
"""

import json
import logging
from datetime import timezone

from pydantic import ValidationError
from sqlalchemy.orm import Session

from ..config import get_settings
from ..models.audit_record import AuditRecord
from ..schemas.audit import AuditParseError, AuditResult, parse_audit_json
from ..schemas.audit_api import AuditDetail
from ..schemas.questions import BoundQuestion
from .evidence import FAIL as EVIDENCE_FAIL
from .evidence import PASS as EVIDENCE_PASS
from .evidence import validate_evidence
from .llm import complete
from .prompts import (
    PROMPT_VERSION,
    TEMPLATE_VERSION,
    build_system_prompt,
    build_user_prompt,
    domain_key,
)
from .scoring import score_items
from .sentences import split_document

logger = logging.getLogger(__name__)


class AuditOutputError(RuntimeError):
    """模型两次输出都无法解析为合法审计结果。"""


class AuditNotFound(LookupError):
    """指定 id 的审计记录不存在。"""


class AuditCorrupt(RuntimeError):
    """已落库的记录无法还原为合法结构。"""


def extract_first_json(raw: str) -> str:
    """只提取首个完整 JSON 对象；提取失败直接报错，不做任何修补。"""
    start = raw.find("{")
    if start < 0:
        raise AuditParseError("模型输出中没有 JSON 对象")
    try:
        _, end = json.JSONDecoder().raw_decode(raw[start:])
    except json.JSONDecodeError as exc:
        raise AuditParseError(f"模型输出不是合法 JSON：{exc.msg}（第 {exc.lineno} 行第 {exc.colno} 列）") from exc
    return raw[start : start + end]


async def _call_and_parse(system_prompt: str, user_prompt: str) -> AuditResult:
    raw = await complete(system_prompt, user_prompt, temperature=0.0)
    return parse_audit_json(extract_first_json(raw))


async def run_audit(
    db: Session,
    *,
    title: str,
    domain: str,
    caption: str,
    method: str,
) -> tuple[AuditRecord, AuditResult]:
    """执行一次审计；成功才写库，返回记录与校验后的结果。"""
    system_prompt = build_system_prompt(domain_key(domain), TEMPLATE_VERSION)
    user_prompt = build_user_prompt(caption, method)

    try:
        result = await _call_and_parse(system_prompt, user_prompt)
    except AuditParseError as first:
        logger.warning("首次输出校验失败，重试一次：%s", first)
        try:
            result = await _call_and_parse(system_prompt, user_prompt)
        except AuditParseError as second:
            raise AuditOutputError(f"模型输出两次均无法解析（已重试 1 次）：{second}") from second

    document = split_document(caption, method)
    failed = 0
    for item in result.items:
        passed, reason = validate_evidence(item, document.caption, document.method)
        if passed:
            item.verification_status = EVIDENCE_PASS
            item.verification_reason = None
        else:
            item.status = "uncertain"
            item.verification_status = EVIDENCE_FAIL
            item.verification_reason = reason
            failed += 1
    logger.info("证据校验完成 items=%s 失败=%s", len(result.items), failed)

    score = score_items(result.items)
    settings = get_settings()
    record = AuditRecord(
        title=title,
        domain=domain,
        input_json=json.dumps({"caption": caption, "method": method}, ensure_ascii=False),
        result_json=result.model_dump_json(),
        score_json=score.model_dump_json(),
        questions_json=json.dumps(result.questions, ensure_ascii=False),
        model_name=settings.llm_model,
        prompt_version=PROMPT_VERSION,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    logger.info(
        "审计已落库 id=%s prompt_version=%s model=%s items=%s",
        record.id,
        PROMPT_VERSION,
        settings.llm_model,
        len(result.items),
    )
    return record, result


def _score_payload(record: AuditRecord, result: AuditResult) -> dict[str, object]:
    """优先读落库评分；旧记录没有 score_json 时按当前规则实时计算。"""
    if record.score_json:
        try:
            data = json.loads(record.score_json)
        except json.JSONDecodeError as exc:
            raise AuditCorrupt(f"审计记录评分损坏（id={record.id}）。") from exc
        if not isinstance(data, dict):
            raise AuditCorrupt(f"审计记录评分格式异常（id={record.id}）。")
        return data
    return score_items(result.items).model_dump()


def _question_items(record: AuditRecord) -> list[BoundQuestion] | None:
    """读取 5-C 生成的绑定问题；旧格式或损坏时返回 None。"""
    if not record.questions_json:
        return None
    try:
        payload = json.loads(record.questions_json)
    except json.JSONDecodeError:
        return None
    if not isinstance(payload, dict):
        return None
    raw_items = payload.get("items")
    if not isinstance(raw_items, list):
        return None
    try:
        return [BoundQuestion.model_validate(item) for item in raw_items]
    except ValidationError:
        return None


def load_audit(db: Session, audit_id: int) -> AuditDetail:
    """按 id 完整还原一份历史报告；数据损坏时显式报错，不返回残缺结构。"""
    record = db.get(AuditRecord, audit_id)
    if record is None:
        raise AuditNotFound(f"审计记录不存在（id={audit_id}）。")

    try:
        result = AuditResult.model_validate_json(record.result_json)
        input_data = json.loads(record.input_json)
    except (ValidationError, json.JSONDecodeError) as exc:
        raise AuditCorrupt(f"审计记录数据损坏（id={audit_id}）。") from exc

    if not isinstance(input_data, dict):
        raise AuditCorrupt(f"审计记录缺少原文（id={audit_id}）。")

    score = _score_payload(record, result)
    question_items = _question_items(record)
    questions = (
        [question.question for question in question_items]
        if question_items is not None
        else result.questions
    )

    return AuditDetail(
        id=record.id,
        title=record.title,
        domain=record.domain,
        created_at=record.created_at.replace(tzinfo=timezone.utc),
        model_name=record.model_name,
        prompt_version=record.prompt_version,
        caption=str(input_data.get("caption", "")),
        method=str(input_data.get("method", "")),
        items=result.items,
        questions=questions,
        question_items=question_items,
        suggestions=result.suggestions,
        score=score,
    )
