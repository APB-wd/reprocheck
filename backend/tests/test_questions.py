"""5-C 追问生成单元测试：规则式、可绑定、可换措辞。"""

from app.schemas.audit import AuditItem, Importance, Status
from app.services.questions import (
    FORBIDDEN_PHRASES,
    generate_questions,
)


def _item(
    name: str,
    status: Status,
    importance: Importance = "high",
    evidence: str = "图 1 展示了样品的 XRD 图谱。",
) -> AuditItem:
    return AuditItem(
        name=name,
        value="",
        status=status,
        importance=importance,
        sentence_ids=["CAPTION-S1"],
        evidence=evidence,
    )


def test_only_missing_partial_with_evidence_are_bound() -> None:
    items = [
        _item("退火温度", "missing", "high"),
        _item("样品配比", "partial", "medium"),
        _item("测试气氛", "provided", "high"),
        _item("循环次数", "missing", "low", evidence="   "),
        _item("反应时间", "uncertain", "high"),
    ]

    questions = generate_questions(items, 0)

    assert [item.item_name for item in questions] == ["退火温度", "样品配比"]
    assert [item.status for item in questions] == ["missing", "partial"]
    assert all(item.evidence.strip() for item in questions)
    assert all(item.sentence_ids for item in questions)
    assert all(item.question for item in questions)
    for item in questions:
        for phrase in FORBIDDEN_PHRASES:
            assert phrase not in item.question


def test_max_five_and_importance_order() -> None:
    items = [
        _item("A", "missing", "high"),
        _item("B", "missing", "low"),
        _item("C", "missing", "medium"),
        _item("D", "partial", "high"),
        _item("E", "missing", "low"),
        _item("F", "partial", "medium"),
        _item("G", "missing", "high"),
    ]

    questions = generate_questions(items, 0)

    assert len(questions) == 5
    assert [item.item_name for item in questions] == ["A", "D", "G", "C", "F"]


def test_fewer_than_three_eligible_does_not_pad() -> None:
    items = [
        _item("退火温度", "missing", "high"),
        _item("样品配比", "partial", "medium"),
        _item("测试气氛", "provided", "high"),
    ]

    questions = generate_questions(items, 0)

    assert len(questions) == 2


def test_no_eligible_items_returns_empty() -> None:
    items = [
        _item("退火温度", "provided", "high"),
        _item("测试气氛", "uncertain", "high"),
    ]

    assert generate_questions(items, 0) == []


def test_same_round_is_stable_and_next_round_changes_wording() -> None:
    items = [
        _item("退火温度", "missing", "high"),
        _item("样品配比", "partial", "medium"),
        _item("循环次数", "missing", "low"),
    ]

    first = generate_questions(items, 0)
    again = generate_questions(items, 0)
    second = generate_questions(items, 1)

    assert [item.question for item in first] == [item.question for item in again]
    assert all(a.question != b.question for a, b in zip(first, second))
    assert [item.item_name for item in first] == [item.item_name for item in second]
