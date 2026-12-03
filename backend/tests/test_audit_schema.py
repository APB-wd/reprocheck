"""3-B 模型输出严格校验的测试。"""

import copy
import json

import pytest

from app.schemas.audit import AuditParseError, AuditResult, parse_audit_json

VALID_PAYLOAD = {
    "items": [
        {
            "name": "退火温度",
            "value": "560 °C",
            "status": "provided",
            "importance": "high",
            "sentence_ids": ["METHOD-S1"],
            "evidence": "The reactions were carried out isothermally at 560 °C.",
        },
        {
            "name": "反应气氛",
            "value": "合成空气与 5 vol% H2",
            "status": "provided",
            "importance": "high",
            "sentence_ids": ["CAPTION-S2"],
            "evidence": "exposed to a flow of synthetic air for oxidation and 5 vol% H2 for the reduction",
        },
        {
            "name": "样品质量",
            "value": "",
            "status": "missing",
            "importance": "medium",
            "sentence_ids": ["CAPTION-S2"],
            "evidence": "a mixture of boron nitride and α-Fe2O3-powder in the weight ratio 10:1",
        },
    ],
    "questions": ["样品质量是多少？"],
    "suggestions": ["补充称量数据与误差范围。"],
}


def _payload() -> dict:
    return copy.deepcopy(VALID_PAYLOAD)


def test_valid_payload_passes() -> None:
    result = parse_audit_json(json.dumps(_payload(), ensure_ascii=False))
    assert isinstance(result, AuditResult)
    assert len(result.items) == 3
    assert result.items[0].status == "provided"


def test_invalid_json_raises() -> None:
    with pytest.raises(AuditParseError, match="不是合法 JSON"):
        parse_audit_json("{items: []}")


def test_illegal_status_rejected() -> None:
    payload = _payload()
    payload["items"][0]["status"] = "unknown"
    with pytest.raises(AuditParseError, match="不符合约定结构"):
        parse_audit_json(json.dumps(payload, ensure_ascii=False))


def test_illegal_importance_rejected() -> None:
    payload = _payload()
    payload["items"][0]["importance"] = "critical"
    with pytest.raises(AuditParseError):
        parse_audit_json(json.dumps(payload, ensure_ascii=False))


def test_extra_item_field_rejected() -> None:
    payload = _payload()
    payload["items"][0]["score"] = 0.8
    with pytest.raises(AuditParseError):
        parse_audit_json(json.dumps(payload, ensure_ascii=False))


def test_extra_top_level_field_rejected() -> None:
    payload = _payload()
    payload["score"] = 85
    with pytest.raises(AuditParseError):
        parse_audit_json(json.dumps(payload, ensure_ascii=False))


def test_too_few_items_rejected() -> None:
    payload = _payload()
    payload["items"] = payload["items"][:2]
    with pytest.raises(AuditParseError):
        parse_audit_json(json.dumps(payload, ensure_ascii=False))


def test_too_many_items_rejected() -> None:
    payload = _payload()
    template = payload["items"][0]
    payload["items"] = [copy.deepcopy(template) for _ in range(13)]
    with pytest.raises(AuditParseError):
        parse_audit_json(json.dumps(payload, ensure_ascii=False))


def test_empty_evidence_allowed_for_downgrade() -> None:
    payload = _payload()
    payload["items"][0]["evidence"] = ""
    result = parse_audit_json(json.dumps(payload, ensure_ascii=False))
    assert result.items[0].evidence == ""


def test_empty_sentence_ids_allowed_for_downgrade() -> None:
    payload = _payload()
    payload["items"][0]["sentence_ids"] = []
    result = parse_audit_json(json.dumps(payload, ensure_ascii=False))
    assert result.items[0].sentence_ids == []


def test_model_supplied_verification_fields_rejected() -> None:
    payload = _payload()
    payload["items"][0]["verification_status"] = "通过"
    with pytest.raises(AuditParseError, match="多余字段"):
        parse_audit_json(json.dumps(payload, ensure_ascii=False))
