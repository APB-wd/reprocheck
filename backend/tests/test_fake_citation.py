"""4-B 编造引用降级用例（复现步骤）。

复现：cd backend && .\\.venv\\Scripts\\python.exe -m pytest tests/test_fake_citation.py -v

流程：模拟模型返回结构合法、但 evidence 写了一段原文中不存在的话，
POST /api/audit 在落库前做证据校验，该条被强制降级为 uncertain，
并写入 verification_status="证据校验失败" 与具体原因。

说明：本文件不含隐藏开关，也不把假数据注入界面；
仅用 monkeypatch 替换模型调用，用于稳定复现「编造引用被拦截」这一分支。
"""

import json
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, get_db
from app.main import app
from app.models import AuditRecord

PAYLOAD = {
    "title": "编造引用复现",
    "domain": "材料科学",
    "caption": "图 1 展示了样品的 XRD 图谱。样品在 560 °C 退火。",
    "method": "样品在空气中测试。",
}

FABRICATED_EVIDENCE = "样品在 1200 °C 退火 12 小时。"


def _items() -> list[dict[str, object]]:
    return [
        {
            "name": "退火温度",
            "value": "560 °C",
            "status": "provided",
            "importance": "high",
            "sentence_ids": ["CAPTION-S2"],
            "evidence": "样品在 560 °C 退火。",
        },
        {
            "name": "退火时间",
            "value": "12 小时",
            "status": "provided",
            "importance": "high",
            "sentence_ids": ["CAPTION-S2"],
            "evidence": FABRICATED_EVIDENCE,
        },
        {
            "name": "测试气氛",
            "value": "",
            "status": "missing",
            "importance": "medium",
            "sentence_ids": ["CAPTION-S1"],
            "evidence": "图 1 展示了样品的 XRD 图谱。",
        },
    ]


def _valid_payload() -> dict[str, object]:
    return {
        "items": _items(),
        "questions": ["退火时间是多少？"],
        "suggestions": ["按原文核对退火条件。"],
    }


@pytest.fixture()
def db_session() -> Iterator[Session]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override() -> Iterator[Session]:
        session = factory()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override
    session = factory()
    yield session
    session.close()
    app.dependency_overrides.clear()


@pytest.fixture()
def client(db_session: Session) -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client


def test_fake_citation_downgraded_and_stored(
    client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def fake_complete(system_prompt: str, user_prompt: str, temperature: float = 0.0) -> str:
        return json.dumps(_valid_payload(), ensure_ascii=False)

    monkeypatch.setattr("app.services.audit_runner.complete", fake_complete)

    response = client.post("/api/audit", json=PAYLOAD)

    assert response.status_code == 201
    items = response.json()["items"]

    fake = items[1]
    assert fake["evidence"] == FABRICATED_EVIDENCE
    assert fake["status"] == "uncertain"
    assert fake["verification_status"] == "证据校验失败"
    assert fake["verification_reason"]
    assert "不一致" in fake["verification_reason"]

    assert items[0]["status"] == "provided"
    assert items[0]["verification_status"] == "通过"
    assert items[2]["status"] == "missing"
    assert items[2]["verification_status"] == "通过"

    stored = db_session.scalar(select(func.count()).select_from(AuditRecord))
    assert stored == 1
    record = db_session.scalars(select(AuditRecord)).one()
    stored_item = json.loads(record.result_json)["items"][1]
    assert stored_item["status"] == "uncertain"
    assert stored_item["verification_status"] == "证据校验失败"
    assert stored_item["verification_reason"]
