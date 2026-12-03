"""4-A 证据校验单元测试：使用假句子表，不调用模型。"""

from app.services.evidence import build_sentence_map, check_evidence

S1 = "图 1 展示了样品的 XRD 图谱。"
S2 = "样品在 560 °C 退火。"
SENTENCES = {"CAPTION-S1": S1, "CAPTION-S2": S2}


def test_exact_match_passes() -> None:
    passed, reason = check_evidence(["CAPTION-S1"], S1, SENTENCES)
    assert passed is True
    assert reason is None


def test_whitespace_difference_passes() -> None:
    passed, reason = check_evidence(["CAPTION-S1"], f"  {S1}\n", SENTENCES)
    assert passed is True
    assert reason is None


def test_missing_sentence_id_fails() -> None:
    passed, reason = check_evidence(["CAPTION-S9"], S1, SENTENCES)
    assert passed is False
    assert reason == "句子 CAPTION-S9 不存在"


def test_evidence_mismatch_fails() -> None:
    passed, reason = check_evidence(["CAPTION-S1"], "图 1 展示了样品的 XRD 图谱", SENTENCES)
    assert passed is False
    assert reason == "引用文本与原文不一致"


def test_empty_evidence_fails() -> None:
    passed, reason = check_evidence(["CAPTION-S1"], "   ", SENTENCES)
    assert passed is False
    assert reason == "证据文本为空"


def test_cross_sentence_concat_fails() -> None:
    passed, reason = check_evidence(["CAPTION-S1", "CAPTION-S2"], f"{S1}{S2}", SENTENCES)
    assert passed is False
    assert reason == "引用文本与原文不一致"


def test_any_referenced_sentence_may_hold_evidence() -> None:
    passed, reason = check_evidence(["CAPTION-S1", "CAPTION-S2"], S2, SENTENCES)
    assert passed is True
    assert reason is None


def test_sentence_map_covers_caption_and_method() -> None:
    mapping = build_sentence_map(S1, S2)
    assert mapping == {"CAPTION-S1": S1, "METHOD-S1": S2}
