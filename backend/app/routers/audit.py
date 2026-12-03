"""审计接口：创建与详情。"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db import get_db
from ..schemas.audit_api import AuditCreated, AuditDetail, AuditRequest
from ..services.audit_runner import (
    AuditCorrupt,
    AuditNotFound,
    AuditOutputError,
    load_audit,
    run_audit,
)
from ..services.llm import LLMCallError, LLMNotConfigured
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


@router.get("/audit/{audit_id}", response_model=AuditDetail)
def get_audit(audit_id: int, db: Session = Depends(get_db)) -> AuditDetail:
    try:
        return load_audit(db, audit_id)
    except AuditNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except AuditCorrupt as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
