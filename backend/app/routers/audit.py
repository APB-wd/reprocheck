"""审计接口：创建与详情。"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db import get_db
from ..schemas.audit_api import AuditCreated, AuditDetail, AuditRequest, HistoryItem
from ..schemas.compare import CompareResponse
from ..schemas.questions import QuestionsRequest, QuestionsResponse
from ..schemas.scoring import ScoreResponse
from ..services.audit_runner import (
    AuditCorrupt,
    AuditNotFound,
    AuditOutputError,
    load_audit,
    run_audit,
)
from ..services.compare import compare_audits
from ..services.history import list_history
from ..services.llm import LLMCallError, LLMNotConfigured
from ..services.questions import (
    generate_questions_at,
    get_questions,
    regenerate_questions,
)
from ..services.scoring import score_items
from ..services.sentences import SentenceSplitError

router = APIRouter(prefix="/api", tags=["audit"])


@router.post("/audit", response_model=AuditCreated, status_code=201)
async def create_audit(payload: AuditRequest, db: Session = Depends(get_db)) -> AuditCreated:
    try:
        record, result = await run_audit(
            db,
            title=payload.title,
            domain=payload.domain,
            caption=payload.caption,
            method=payload.method,
        )
    except SentenceSplitError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except LLMNotConfigured as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except LLMCallError as exc:
        status = 504 if "Timeout" in str(exc) else 502
        raise HTTPException(status_code=status, detail=str(exc)) from exc
    except AuditOutputError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return AuditCreated(
        id=record.id,
        prompt_version=record.prompt_version,
        items=result.items,
        questions=result.questions,
        suggestions=result.suggestions,
    )


@router.get("/audit/history", response_model=list[HistoryItem])
def get_audit_history(db: Session = Depends(get_db)) -> list[HistoryItem]:
    return list_history(db)


@router.get("/audit/{audit_id}/score", response_model=ScoreResponse)
def get_audit_score(audit_id: int, db: Session = Depends(get_db)) -> ScoreResponse:
    try:
        detail = load_audit(db, audit_id)
    except AuditNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except AuditCorrupt as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return score_items(detail.items)


@router.get("/audit/{audit_id}/questions", response_model=QuestionsResponse)
def get_audit_questions(audit_id: int, db: Session = Depends(get_db)) -> QuestionsResponse:
    try:
        return get_questions(db, audit_id)
    except AuditNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except AuditCorrupt as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post("/audit/{audit_id}/questions", response_model=QuestionsResponse)
def generate_audit_questions(
    audit_id: int,
    payload: QuestionsRequest | None = None,
    db: Session = Depends(get_db),
) -> QuestionsResponse:
    try:
        return generate_questions_at(db, audit_id, payload.round if payload else 0)
    except AuditNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except AuditCorrupt as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post("/audit/{audit_id}/questions/regenerate", response_model=QuestionsResponse)
def regenerate_audit_questions(
    audit_id: int, db: Session = Depends(get_db)
) -> QuestionsResponse:
    try:
        return regenerate_questions(db, audit_id)
    except AuditNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except AuditCorrupt as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/audit/{audit_id}/compare/{prev_id}", response_model=CompareResponse)
def compare_audit(
    audit_id: int, prev_id: int, db: Session = Depends(get_db)
) -> CompareResponse:
    try:
        return compare_audits(db, audit_id, prev_id)
    except AuditNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except AuditCorrupt as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/audit/{audit_id}", response_model=AuditDetail)
def get_audit(audit_id: int, db: Session = Depends(get_db)) -> AuditDetail:
    try:
        return load_audit(db, audit_id)
    except AuditNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except AuditCorrupt as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
