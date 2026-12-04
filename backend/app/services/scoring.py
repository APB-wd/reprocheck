"""5-A 五维评分：确定性计算，不调用模型。

规则来自 AGENTS §4 与 5-A 规划：
- S = Σ(Wi×Pi) / Σ(Wi) × 100%，Wi：high=3 / medium=2 / low=1，
  Pi：provided=1 / partial=0.5 / missing=0；
- uncertain 不计入分子与分母，单独统计；
- 有效评估项（非 uncertain）少于 3 个时 insufficient=true，不返回百分比。

维度归属按要素名关键词判定，顺序固定；无法归属的归入「图表定义」。
"""

from ..schemas.audit import AuditItem
from ..schemas.scoring import DimensionScore, ScoreResponse, StatusCounts

DIMENSIONS: tuple[tuple[str, str], ...] = (
    ("parameters", "实验参数"),
    ("steps", "实验步骤"),
    ("materials", "材料与设备"),
    ("data", "数据处理"),
    ("chart", "图表定义"),
)

DIMENSION_LABELS: dict[str, str] = dict(DIMENSIONS)
DEFAULT_DIMENSION = "chart"

WEIGHTS: dict[str, int] = {"high": 3, "medium": 2, "low": 1}
POINTS: dict[str, float] = {"provided": 1.0, "partial": 0.5, "missing": 0.0}
UNCERTAIN = "uncertain"
MIN_VALID_ITEMS = 3

# 顺序即优先级：先匹配到的维度生效。
_DIMENSION_KEYWORDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "data",
        ("拟合", "校正", "归一化", "平滑", "统计", "误差", "残差", "算法", "数据处理", "软件", "基线"),
    ),
    (
        "chart",
        ("图例", "坐标", "标注", "颜色", "曲线", "呈现", "误差棒", "图表", "图示"),
    ),
    (
        "parameters",
        (
            "温度", "时间", "压力", "流速", "速率", "功率", "频率", "电压", "电流", "波长",
            "浓度", "曝光", "扫描范围", "步长", "循环", "气氛", "湿度", "pH", "参数",
            "分辨率", "几何", "时长",
        ),
    ),
    (
        "steps",
        ("步骤", "流程", "制备", "预处理", "清洗", "干燥", "退火", "烧结", "沉积", "合成", "操作"),
    ),
    (
        "materials",
        (
            "样品", "材料", "组成", "配比", "反应器", "设备", "仪器", "靶材", "坩埚",
            "毛细管", "床层", "尺寸", "质量", "纯度", "试剂", "溶剂", "基底",
        ),
    ),
)


def assign_dimension(item: AuditItem) -> str:
    """按要素名关键词给条目分配维度；无法归属时归入「图表定义」。"""
    for dimension, keywords in _DIMENSION_KEYWORDS:
        if any(keyword in item.name for keyword in keywords):
            return dimension
    return DEFAULT_DIMENSION


def score_items(items: list[AuditItem]) -> ScoreResponse:
    """计算总分、五维得分与状态计数；uncertain 不进分母。"""
    counts = {"provided": 0, "partial": 0, "missing": 0, "uncertain": 0}
    buckets = {
        key: {"numerator": 0.0, "denominator": 0, "valid": 0, "uncertain": 0}
        for key, _ in DIMENSIONS
    }

    for item in items:
        counts[item.status] += 1
        bucket = buckets[assign_dimension(item)]
        if item.status == UNCERTAIN:
            bucket["uncertain"] += 1
            continue
        weight = WEIGHTS[item.importance]
        bucket["numerator"] += weight * POINTS[item.status]
        bucket["denominator"] += weight
        bucket["valid"] += 1

    valid_total = sum(bucket["valid"] for bucket in buckets.values())
    insufficient = valid_total < MIN_VALID_ITEMS

    dimensions: list[DimensionScore] = []
    for key, label in DIMENSIONS:
        bucket = buckets[key]
        if insufficient or bucket["denominator"] == 0:
            dimension_score = None
        else:
            dimension_score = round(bucket["numerator"] / bucket["denominator"] * 100, 1)
        dimensions.append(
            DimensionScore(
                key=key,
                label=label,
                score=dimension_score,
                valid_count=bucket["valid"],
                uncertain_count=bucket["uncertain"],
            )
        )

    if insufficient:
        total = None
    else:
        numerator = sum(bucket["numerator"] for bucket in buckets.values())
        denominator = sum(bucket["denominator"] for bucket in buckets.values())
        total = round(numerator / denominator * 100, 1)

    return ScoreResponse(
        total=total,
        dimensions=dimensions,
        counts=StatusCounts(**counts),
        uncertain_count=counts[UNCERTAIN],
        insufficient=insufficient,
    )
