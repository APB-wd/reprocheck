"""5-A 五维评分单元测试：确定性计算，不调用模型。"""

from app.schemas.audit import AuditItem
from app.schemas.audit import Status, Importance
from app.services.scoring import DIMENSIONS, assign_dimension, score_items


def _item(name: str, status: Status, importance: Importance = "high") -> AuditItem:
    return AuditItem(
        name=name,
        value="",
        status=status,
        importance=importance,
        sentence_ids=["CAPTION-S1"],
        evidence="图 1 展示了样品的 XRD 图谱。",
    )


def test_all_provided_scores_100() -> None:
    items = [
        _item("退火温度", "provided", "high"),
        _item("气体流速", "provided", "medium"),
        _item("样品质量", "provided", "low"),
    ]

    result = score_items(items)

    assert result.total == 100.0
    assert result.insufficient is False
    assert result.counts.provided == 3
    assert result.uncertain_count == 0
    for dimension in result.dimensions:
        if dimension.valid_count:
            assert dimension.score == 100.0


def test_all_missing_scores_0() -> None:
    items = [
        _item("退火温度", "missing", "high"),
        _item("气体流速", "missing", "medium"),
        _item("样品质量", "missing", "low"),
    ]

    result = score_items(items)

    assert result.total == 0.0
    assert result.insufficient is False
    assert result.counts.missing == 3
    for dimension in result.dimensions:
        if dimension.valid_count:
            assert dimension.score == 0.0


def test_mixed_hand_calculation() -> None:
    """手算对照：分子 3+1+0+0=4，分母 3+2+1+3=9，4/9=44.4%。"""
    items = [
        _item("退火温度", "provided", "high"),  # parameters: 3×1=3 / 3
        _item("样品组成与配比", "partial", "medium"),  # materials: 2×0.5=1 / 2
        _item("SMS 拟合流程", "missing", "low"),  # data: 1×0=0 / 1
        _item("反应气氛", "uncertain", "medium"),  # parameters: 不计入
        _item("光谱呈现方式", "missing", "high"),  # chart: 3×0=0 / 3
    ]

    result = score_items(items)

    assert result.total == 44.4
    assert result.insufficient is False
    assert result.counts.provided == 1
    assert result.counts.partial == 1
    assert result.counts.missing == 2
    assert result.counts.uncertain == 1
    assert result.uncertain_count == 1

    scores = {dimension.key: dimension for dimension in result.dimensions}
    assert scores["parameters"].score == 100.0
    assert scores["parameters"].valid_count == 1
    assert scores["parameters"].uncertain_count == 1
    assert scores["materials"].score == 50.0
    assert scores["data"].score == 0.0
    assert scores["chart"].score == 0.0
    assert scores["steps"].score is None
    assert scores["steps"].valid_count == 0


def test_two_valid_items_insufficient() -> None:
    items = [
        _item("退火温度", "provided", "high"),
        _item("光谱呈现方式", "missing", "low"),
        _item("反应气氛", "uncertain", "medium"),
    ]

    result = score_items(items)

    assert result.insufficient is True
    assert result.total is None
    assert result.counts.provided == 1
    assert result.counts.missing == 1
    assert result.counts.uncertain == 1
    assert result.uncertain_count == 1
    assert all(dimension.score is None for dimension in result.dimensions)


def test_all_uncertain_insufficient() -> None:
    items = [
        _item("退火温度", "uncertain", "high"),
        _item("反应气氛", "uncertain", "medium"),
        _item("样品质量", "uncertain", "low"),
    ]

    result = score_items(items)

    assert result.insufficient is True
    assert result.total is None
    assert result.counts.uncertain == 3
    assert result.uncertain_count == 3
    assert all(dimension.score is None for dimension in result.dimensions)
    assert all(dimension.valid_count == 0 for dimension in result.dimensions)


def test_assign_dimension_rules_and_default() -> None:
    assert assign_dimension(_item("退火温度", "provided")) == "parameters"
    assert assign_dimension(_item("气体流速", "provided")) == "parameters"
    assert assign_dimension(_item("SMS 拟合流程", "provided")) == "data"
    assert assign_dimension(_item("样品组成与配比", "provided")) == "materials"
    assert assign_dimension(_item("反应器类型", "provided")) == "materials"
    assert assign_dimension(_item("光谱呈现方式", "provided")) == "chart"
    assert assign_dimension(_item("退火步骤", "provided")) == "steps"
    assert assign_dimension(_item("其它未分类要素", "provided")) == "chart"
    assert [key for key, _ in DIMENSIONS] == ["parameters", "steps", "materials", "data", "chart"]
