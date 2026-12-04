"""POST /api/audit 的成功、失败、重试与占位路由测试。"""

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
from app.schemas.audit import AuditParseError
from app.services.prompts import PROMPT_VERSION


def _items() -> list[dict[str, object]]:
    return [
        {
            "name": "退火温度",
            "value": "560 °C",
            "status": "provided",
            "importance": "high",
            "sentence_ids": ["CAPTION-S1"],
            "evidence": "图 1 展示了样品的 XRD 图谱。",
        },
        {
            "name": "测试气氛",
            "value": "",
            "status": "missing",
            "importance": "high",
            "sentence_ids": ["CAPTION-S1"],
            "evidence": "图 1 展示了样品的 XRD 图谱。",
        },
        {
            "name": "重复次数",
            "value": "",
            "status": "uncertain",
            "importance": "low",
            "sentence_ids": ["CAPTION-S1"],
            "evidence": "图 1 展示了样品的 XRD 图谱。",
        },
    ]


def _valid_payload() -> dict[str, object]:
    return {"items": _items(), "questions": ["请补充测试气氛。"], "suggestions": ["按原文核对参数。"]}


PAYLOAD = {
    "title": "测试论文",
    "domain": "材料科学",
    "caption": "图 1 展示了样品的 XRD 图谱。",
    "method": "样品在空气中测试。",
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


def _count(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(AuditRecord)) or 0


def test_create_audit_success(client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch) -> None:
    async def fake_complete(system_prompt: str, user_prompt: str, temperature: float = 0.0) -> str:
        return json.dumps(_valid_payload(), ensure_ascii=False)

    monkeypatch.setattr("app.services.audit_runner.complete", fake_complete)

    response = client.post("/api/audit", json=PAYLOAD)

    assert response.status_code == 201
    body = response.json()
    assert set(body) == {"id", "prompt_version", "items", "questions", "suggestions"}
    assert body["prompt_version"] == PROMPT_VERSION
    assert len(body["items"]) == 3
    assert _count(db_session) == 1

    record = db_session.scalars(select(AuditRecord)).one()
    stored_input = json.loads(record.input_json)
    assert stored_input["caption"] == PAYLOAD["caption"]
    assert stored_input["method"] == PAYLOAD["method"]
    assert record.model_name
    assert record.prompt_version == PROMPT_VERSION
    stored_score = json.loads(record.score_json or "{}")
    assert stored_score["insufficient"] is True
    assert stored_score["total"] is None


def test_non_json_rejected_without_write(
    client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls = 0

    async def fake_complete(system_prompt: str, user_prompt: str, temperature: float = 0.0) -> str:
        nonlocal calls
        calls += 1
        return "抱歉，我无法完成这个请求。"

    monkeypatch.setattr("app.services.audit_runner.complete", fake_complete)

    response = client.post("/api/audit", json=PAYLOAD)

    assert response.status_code == 422
    assert "两次均无法解析" in response.json()["detail"]
    assert calls == 2
    assert _count(db_session) == 0


def test_missing_field_rejected(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    payload = _valid_payload()
    payload["items"][0].pop("evidence")  # type: ignore[union-attr]

    async def fake_complete(system_prompt: str, user_prompt: str, temperature: float = 0.0) -> str:
        return json.dumps(payload, ensure_ascii=False)

    monkeypatch.setattr("app.services.audit_runner.complete", fake_complete)

    response = client.post("/api/audit", json=PAYLOAD)

    assert response.status_code == 422
    assert "不符合约定结构" in response.json()["detail"]


def test_invalid_status_rejected(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    payload = _valid_payload()
    payload["items"][0]["status"] = "done"  # type: ignore[index]

    async def fake_complete(system_prompt: str, user_prompt: str, temperature: float = 0.0) -> str:
        return json.dumps(payload, ensure_ascii=False)

    monkeypatch.setattr("app.services.audit_runner.complete", fake_complete)

    response = client.post("/api/audit", json=PAYLOAD)

    assert response.status_code == 422
    assert "items.0.status" in response.json()["detail"]


def test_markdown_wrapped_json_extracted(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    async def fake_complete(system_prompt: str, user_prompt: str, temperature: float = 0.0) -> str:
        body = json.dumps(_valid_payload(), ensure_ascii=False)
        return f"```json\n{body}\n```"

    monkeypatch.setattr("app.services.audit_runner.complete", fake_complete)

    response = client.post("/api/audit", json=PAYLOAD)

    assert response.status_code == 201
    assert len(response.json()["items"]) == 3


def test_evidence_mismatch_downgraded(
    client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    payload = _valid_payload()
    payload["items"][0]["evidence"] = "图 1 展示了样品的 XRD 图谱"  # type: ignore[index]

    async def fake_complete(system_prompt: str, user_prompt: str, temperature: float = 0.0) -> str:
        return json.dumps(payload, ensure_ascii=False)

    monkeypatch.setattr("app.services.audit_runner.complete", fake_complete)

    response = client.post("/api/audit", json=PAYLOAD)

    assert response.status_code == 201
    items = response.json()["items"]
    assert items[0]["status"] == "uncertain"
    assert items[0]["verification_status"] == "证据校验失败"
    assert "不一致" in items[0]["verification_reason"]
    for item in items[1:]:
        assert item["verification_status"] == "通过"
        assert item["verification_reason"] is None
    assert _count(db_session) == 1

    stored = db_session.scalars(select(AuditRecord)).one()
    stored_items = json.loads(stored.result_json)["items"]
    assert stored_items[0]["status"] == "uncertain"
    assert stored_items[0]["verification_status"] == "证据校验失败"


def test_empty_evidence_downgraded(
    client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    payload = _valid_payload()
    payload["items"][0]["evidence"] = ""  # type: ignore[index]

    async def fake_complete(system_prompt: str, user_prompt: str, temperature: float = 0.0) -> str:
        return json.dumps(payload, ensure_ascii=False)

    monkeypatch.setattr("app.services.audit_runner.complete", fake_complete)

    response = client.post("/api/audit", json=PAYLOAD)

    assert response.status_code == 201
    items = response.json()["items"]
    assert items[0]["status"] == "uncertain"
    assert items[0]["verification_status"] == "证据校验失败"
    assert items[0]["verification_reason"] == "证据文本为空"
    assert items[1]["verification_status"] == "通过"
    assert _count(db_session) == 1


def test_retry_once_then_success(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    calls = 0

    async def fake_complete(system_prompt: str, user_prompt: str, temperature: float = 0.0) -> str:
        nonlocal calls
        calls += 1
        if calls == 1:
            return "not json"
        return json.dumps(_valid_payload(), ensure_ascii=False)

    monkeypatch.setattr("app.services.audit_runner.complete", fake_complete)

    response = client.post("/api/audit", json=PAYLOAD)

    assert response.status_code == 201
    assert calls == 2


def test_extract_first_json_rejects_truncated() -> None:
    from app.services.audit_runner import extract_first_json

    with pytest.raises(AuditParseError):
        extract_first_json('{"items": [')


def test_get_audit_detail_restores_record(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def fake_complete(system_prompt: str, user_prompt: str, temperature: float = 0.0) -> str:
        return json.dumps(_valid_payload(), ensure_ascii=False)

    monkeypatch.setattr("app.services.audit_runner.complete", fake_complete)
    created = client.post("/api/audit", json=PAYLOAD).json()

    response = client.get(f"/api/audit/{created['id']}")

    assert response.status_code == 200
    body = response.json()
    assert body["title"] == PAYLOAD["title"]
    assert body["domain"] == PAYLOAD["domain"]
    assert body["caption"] == PAYLOAD["caption"]
    assert body["method"] == PAYLOAD["method"]
    assert body["items"] == created["items"]
    assert body["questions"] == ["请补充测试气氛。"]
    assert body["question_items"] is None
    assert body["suggestions"] == ["按原文核对参数。"]
    assert body["score"] is not None
    assert body["score"]["insufficient"] is True
    assert body["score"]["total"] is None
    assert body["model_name"]
    assert body["prompt_version"] == PROMPT_VERSION
    assert body["created_at"]


def test_get_audit_detail_not_found(client: TestClient) -> None:
    response = client.get("/api/audit/999")

    assert response.status_code == 404
    assert "不存在" in response.json()["detail"]


def test_get_audit_score(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    items = _items()
    for item in items:
        item["status"] = "provided"
    payload = {"items": items, "questions": [], "suggestions": []}

    async def fake_complete(system_prompt: str, user_prompt: str, temperature: float = 0.0) -> str:
        return json.dumps(payload, ensure_ascii=False)

    monkeypatch.setattr("app.services.audit_runner.complete", fake_complete)
    created = client.post("/api/audit", json=PAYLOAD).json()

    response = client.get(f"/api/audit/{created['id']}/score")

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"total", "dimensions", "counts", "uncertain_count", "insufficient"}
    assert body["total"] == 100.0
    assert body["insufficient"] is False
    assert body["counts"] == {"provided": 3, "partial": 0, "missing": 0, "uncertain": 0}
    assert body["uncertain_count"] == 0
    assert [dimension["label"] for dimension in body["dimensions"]] == [
        "实验参数",
        "实验步骤",
        "材料与设备",
        "数据处理",
        "图表定义",
    ]


def test_get_audit_score_not_found(client: TestClient) -> None:
    response = client.get("/api/audit/999/score")

    assert response.status_code == 404
    assert "不存在" in response.json()["detail"]


def _named_items(entries: list[tuple[str, str]]) -> list[dict[str, object]]:
    return [
        {
            "name": name,
            "value": "",
            "status": status,
            "importance": "high",
            "sentence_ids": ["CAPTION-S1"],
            "evidence": "图 1 展示了样品的 XRD 图谱。",
        }
        for name, status in entries
    ]


def _create_named(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    title: str,
    entries: list[tuple[str, str]],
) -> dict[str, object]:
    payload = {"items": _named_items(entries), "questions": [], "suggestions": []}

    async def fake_complete(system_prompt: str, user_prompt: str, temperature: float = 0.0) -> str:
        return json.dumps(payload, ensure_ascii=False)

    monkeypatch.setattr("app.services.audit_runner.complete", fake_complete)
    return client.post("/api/audit", json={**PAYLOAD, "title": title}).json()


def test_compare_audits(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    previous = _create_named(
        client,
        monkeypatch,
        "补材料前",
        [
            ("退火 温度", "provided"),
            ("气体流速", "missing"),
            ("循环次数", "missing"),
            ("样品配比", "partial"),
            ("反应气氛", "provided"),
        ],
    )
    current = _create_named(
        client,
        monkeypatch,
        "补材料后",
        [
            ("退火温度", "missing"),
            ("气体流速", "provided"),
            ("循环次数", "missing"),
            ("样品配比", "provided"),
            ("反应气氛", "provided"),
        ],
    )

    response = client.get(f"/api/audit/{current['id']}/compare/{previous['id']}")

    assert response.status_code == 200
    body = response.json()
    assert body["current_id"] == current["id"]
    assert body["prev_id"] == previous["id"]
    assert [item["name"] for item in body["added_closed"]] == ["气体流速", "样品配比"]
    assert [item["name"] for item in body["still_missing"]] == ["循环次数"]
    assert [item["name"] for item in body["newly_missing"]] == ["退火温度"]
    assert body["detail_available"] is True
    assert body["match"] == {"matched": 5, "current_total": 5, "prev_total": 5, "ratio": 1.0}
    assert body["note"] is None
    assert body["counts"] == {"added_closed": 2, "still_missing": 1, "newly_missing": 1}
    assert body["score_delta"]["total"] == {"current": 60.0, "prev": 50.0, "delta": 10.0}
    dimensions = {item["key"]: item for item in body["score_delta"]["dimensions"]}
    assert dimensions["parameters"]["delta"] == 0.0
    assert dimensions["materials"]["delta"] == 50.0


def test_compare_not_found(client: TestClient) -> None:
    response = client.get("/api/audit/999/compare/1")

    assert response.status_code == 404
    assert "不存在" in response.json()["detail"]


def _create_with_title(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, title: str
) -> dict[str, object]:
    payload = _valid_payload()

    async def fake_complete(system_prompt: str, user_prompt: str, temperature: float = 0.0) -> str:
        return json.dumps(payload, ensure_ascii=False)

    monkeypatch.setattr("app.services.audit_runner.complete", fake_complete)
    return client.post("/api/audit", json={**PAYLOAD, "title": title}).json()


def test_history_lists_newest_first(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    first = _create_with_title(client, monkeypatch, "第一条")
    second = _create_with_title(client, monkeypatch, "第二条")

    response = client.get("/api/audit/history")

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 2
    assert [item["id"] for item in body] == [second["id"], first["id"]]
    assert set(body[0]) == {"id", "title", "domain", "total", "created_at"}
    assert body[0]["title"] == "第二条"
    assert body[0]["domain"] == PAYLOAD["domain"]
    assert body[0]["total"] is None
    assert body[0]["created_at"]


def test_history_limits_to_twenty(client: TestClient, db_session: Session) -> None:
    for index in range(22):
        db_session.add(
            AuditRecord(
                title=f"历史 {index}",
                domain="材料科学",
                input_json="{}",
                result_json="{}",
                score_json=json.dumps({"total": 50.0}),
                questions_json="[]",
                model_name="test-model",
                prompt_version="v1.0.0",
            )
        )
    db_session.commit()

    body = client.get("/api/audit/history").json()

    assert len(body) == 20
    assert all(item["total"] == 50.0 for item in body)
    ids = [item["id"] for item in body]
    assert ids == sorted(ids, reverse=True)


def test_detail_computes_legacy_score(client: TestClient, db_session: Session) -> None:
    record = AuditRecord(
        title="旧记录",
        domain="材料科学",
        input_json=json.dumps({"caption": PAYLOAD["caption"], "method": PAYLOAD["method"]}, ensure_ascii=False),
        result_json=json.dumps(_valid_payload(), ensure_ascii=False),
        score_json=None,
        questions_json=json.dumps(["旧问题"], ensure_ascii=False),
        model_name="test-model",
        prompt_version="v1.0.0",
    )
    db_session.add(record)
    db_session.commit()
    db_session.refresh(record)

    body = client.get(f"/api/audit/{record.id}").json()

    assert body["score"]["insufficient"] is True
    assert body["score"]["total"] is None
    assert body["question_items"] is None
    assert body["questions"] == ["请补充测试气氛。"]


def test_detail_restores_bound_questions(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    items = _items()
    items[2]["status"] = "partial"
    payload = {"items": items, "questions": [], "suggestions": []}

    async def fake_complete(system_prompt: str, user_prompt: str, temperature: float = 0.0) -> str:
        return json.dumps(payload, ensure_ascii=False)

    monkeypatch.setattr("app.services.audit_runner.complete", fake_complete)
    created = client.post("/api/audit", json=PAYLOAD).json()
    generated = client.get(f"/api/audit/{created['id']}/questions").json()

    detail = client.get(f"/api/audit/{created['id']}").json()

    assert detail["question_items"] == generated["items"]
    assert detail["questions"] == [item["question"] for item in generated["items"]]


def test_questions_generate_and_regenerate(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    items = _items()
    items[2]["status"] = "partial"
    payload = {"items": items, "questions": [], "suggestions": []}

    async def fake_complete(system_prompt: str, user_prompt: str, temperature: float = 0.0) -> str:
        return json.dumps(payload, ensure_ascii=False)

    monkeypatch.setattr("app.services.audit_runner.complete", fake_complete)
    created = client.post("/api/audit", json=PAYLOAD).json()

    first = client.get(f"/api/audit/{created['id']}/questions")
    assert first.status_code == 200
    body = first.json()
    assert body["audit_id"] == created["id"]
    assert body["round"] == 0
    assert len(body["items"]) == 2
    assert {item["item_name"] for item in body["items"]} == {"测试气氛", "重复次数"}
    for item in body["items"]:
        assert item["status"] in {"missing", "partial"}
        assert item["evidence"]
        assert item["sentence_ids"]
        assert item["question"]
        assert "复现成功率" not in item["question"]
        assert "能否复现" not in item["question"]

    again = client.get(f"/api/audit/{created['id']}/questions").json()
    assert again == body

    regenerated = client.post(f"/api/audit/{created['id']}/questions/regenerate")
    assert regenerated.status_code == 200
    regen_body = regenerated.json()
    assert regen_body["round"] == 1
    assert [item["question"] for item in regen_body["items"]] != [
        item["question"] for item in body["items"]
    ]

    stored = client.get(f"/api/audit/{created['id']}/questions").json()
    assert stored == regen_body

    explicit = client.post(f"/api/audit/{created['id']}/questions", json={"round": 2})
    assert explicit.status_code == 200
    assert explicit.json()["round"] == 2
    assert [item["question"] for item in explicit.json()["items"]] != [
        item["question"] for item in regen_body["items"]
    ]


def test_get_audit_questions_not_found(client: TestClient) -> None:
    response = client.get("/api/audit/999/questions")

    assert response.status_code == 404
    assert "不存在" in response.json()["detail"]


def test_get_audit_detail_corrupt_record(client: TestClient, db_session: Session) -> None:
    record = AuditRecord(
        title="损坏记录",
        domain="其他",
        input_json='{"caption":"a","method":""}',
        result_json="not json",
        score_json=None,
        questions_json="[]",
        model_name="test-model",
        prompt_version="v1.0.0",
    )
    db_session.add(record)
    db_session.commit()
    db_session.refresh(record)

    response = client.get(f"/api/audit/{record.id}")

    assert response.status_code == 500
    assert "数据损坏" in response.json()["detail"]


@pytest.mark.parametrize(
    "patch",
    [
        {"caption": "   "},
        {"domain": "化学"},
        {"title": ""},
    ],
)
def test_request_validation(client: TestClient, patch: dict[str, object]) -> None:
    payload = {**PAYLOAD, **patch}

    response = client.post("/api/audit", json=payload)

    assert response.status_code == 422
