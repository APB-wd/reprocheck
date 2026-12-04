"""6-C 对比单元测试：名称归一化、三组归类、分数差值。"""

from app.schemas.audit import AuditItem, Importance, Status
from app.services.compare import build_compare_response, normalize_name
from app.services.scoring import score_items


def _item(name: str, status: Status, importance: Importance = "high") -> AuditItem:
    return AuditItem(
        name=name,
        value="",
        status=status,
        importance=importance,
        sentence_ids=["CAPTION-S1"],
        evidence="图 1 展示了样品的 XRD 图谱。",
    )


def test_normalize_name_only_whitespace_and_width() -> None:
    assert normalize_name("退火 温度") == "退火温度"
    assert normalize_name("ＡＢＣ　１２３") == "ABC123"
    assert normalize_name("退火温度") != normalize_name("反应温度")


def test_groups_and_score_delta() -> None:
    prev_items = [
        _item("退火 温度", "provided"),
        _item("气体流速", "missing"),
        _item("循环次数", "missing"),
        _item("样品配比", "partial"),
        _item("反应气氛", "provided"),
    ]
    current_items = [
        _item("退火温度", "missing"),
        _item("气体流速", "provided"),
        _item("循环次数", "missing"),
        _item("样品配比", "provided"),
        _item("反应气氛", "provided"),
    ]

    result = build_compare_response(
        current_id=2,
        prev_id=1,
        current_items=current_items,
        prev_items=prev_items,
        current_score=score_items(current_items).model_dump(),
        prev_score=score_items(prev_items).model_dump(),
    )

    assert [item.name for item in result.added_closed] == ["气体流速", "样品配比"]
    assert [item.name for item in result.still_missing] == ["循环次数"]
    assert [item.name for item in result.newly_missing] == ["退火温度"]
    assert result.detail_available is True
    assert result.match.matched == 5
    assert result.match.ratio == 1.0
    assert result.note is None
    assert result.counts.added_closed == 2
    assert result.counts.still_missing == 1
    assert result.counts.newly_missing == 1
    assert result.added_closed[0].prev_status == "missing"
    assert result.added_closed[0].current_status == "provided"
    assert result.newly_missing[0].prev_status == "provided"
    assert result.newly_missing[0].current_status == "missing"

    assert result.score_delta.total.current == 60.0
    assert result.score_delta.total.prev == 50.0
    assert result.score_delta.total.delta == 10.0

    dimensions = {dimension.key: dimension for dimension in result.score_delta.dimensions}
    assert dimensions["parameters"].current == 50.0
    assert dimensions["parameters"].prev == 50.0
    assert dimensions["parameters"].delta == 0.0
    assert dimensions["materials"].current == 100.0
    assert dimensions["materials"].prev == 50.0
    assert dimensions["materials"].delta == 50.0
    assert dimensions["steps"].delta is None


def test_no_fuzzy_or_synonym_matching() -> None:
    prev_items = [
        _item("退火温度", "provided"),
        _item("反应温度", "missing"),
        _item("样品配比", "missing"),
    ]
    current_items = [
        _item("退火温度", "missing"),
        _item("测试温度", "provided"),
        _item("样品配比", "missing"),
    ]

    result = build_compare_response(
        current_id=2,
        prev_id=1,
        current_items=current_items,
        prev_items=prev_items,
        current_score=None,
        prev_score=None,
    )

    assert [item.name for item in result.newly_missing] == ["退火温度"]
    assert [item.name for item in result.still_missing] == ["样品配比"]
    assert result.added_closed == []
    assert result.score_delta.total.current is None
    assert result.score_delta.total.delta is None


def test_low_name_match_degrades_to_counts_only() -> None:
    prev_items = [
        _item("旧名称一", "provided"),
        _item("旧名称二", "missing"),
        _item("旧名称三", "missing"),
    ]
    current_items = [
        _item("新名称一", "missing"),
        _item("新名称二", "provided"),
        _item("新名称三", "missing"),
    ]

    result = build_compare_response(
        current_id=2,
        prev_id=1,
        current_items=current_items,
        prev_items=prev_items,
        current_score=None,
        prev_score=None,
    )

    assert result.detail_available is False
    assert result.match.matched == 0
    assert result.match.ratio == 0.0
    assert result.note is not None
    assert "匹配率过低" in result.note
    assert result.added_closed == []
    assert result.still_missing == []
    assert result.newly_missing == []
    assert result.counts.added_closed == 0
    assert result.counts.still_missing == 0
    assert result.counts.newly_missing == 0
