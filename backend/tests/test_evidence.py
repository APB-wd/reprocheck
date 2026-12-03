"""4-A/4-E 证据校验单元测试：使用假句子表，不调用模型。"""

from app.schemas.audit import AuditItem
from app.schemas.sentences import SentenceItem
from app.services.evidence import validate_evidence
from app.services.sentences import split_document

S1 = "图 1 展示了样品的 XRD 图谱。"
S2 = "样品在 560 °C 退火。"
S3 = "样品在空气中测试。"

CAPTION = [SentenceItem(id="CAPTION-S1", text=S1), SentenceItem(id="CAPTION-S2", text=S2)]
METHOD = [SentenceItem(id="METHOD-S1", text=S3)]


def _item(sentence_ids: list[str], evidence: str) -> AuditItem:
    return AuditItem(
        name="测试要素",
        value="",
        status="provided",
        importance="high",
        sentence_ids=sentence_ids,
        evidence=evidence,
    )


def test_exact_match_passes() -> None:
    passed, reason = validate_evidence(_item(["CAPTION-S1"], S1), CAPTION, METHOD)
    assert passed is True
    assert reason is None


def test_whitespace_difference_passes() -> None:
    passed, reason = validate_evidence(_item(["CAPTION-S1"], f"  {S1}\n"), CAPTION, METHOD)
    assert passed is True
    assert reason is None


def test_missing_sentence_id_fails() -> None:
    passed, reason = validate_evidence(_item(["CAPTION-S9"], S1), CAPTION, METHOD)
    assert passed is False
    assert reason == "句子 CAPTION-S9 不存在"


def test_evidence_mismatch_fails() -> None:
    passed, reason = validate_evidence(_item(["CAPTION-S1"], "图 1 展示了样品的 XRD 图谱"), CAPTION, METHOD)
    assert passed is False
    assert reason == "引用文本与原文不一致"


def test_empty_evidence_fails() -> None:
    passed, reason = validate_evidence(_item(["CAPTION-S1"], "   "), CAPTION, METHOD)
    assert passed is False
    assert reason == "证据文本为空"


def test_cross_sentence_concat_fails() -> None:
    passed, reason = validate_evidence(_item(["CAPTION-S1", "CAPTION-S2"], f"{S1}{S2}"), CAPTION, METHOD)
    assert passed is False
    assert reason == "引用文本与原文不一致"


def test_any_referenced_sentence_may_hold_evidence() -> None:
    passed, reason = validate_evidence(_item(["CAPTION-S1", "CAPTION-S2"], S2), CAPTION, METHOD)
    assert passed is True
    assert reason is None


def test_split_document_ids_match_validation() -> None:
    document = split_document(S1, S3)
    passed, reason = validate_evidence(_item(["METHOD-S1"], S3), document.caption, document.method)
    assert passed is True
    assert reason is None
