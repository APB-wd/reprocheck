"""5-A 评分响应模型。"""

from pydantic import BaseModel, ConfigDict


class StatusCounts(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provided: int
    partial: int
    missing: int
    uncertain: int


class DimensionScore(BaseModel):
    model_config = ConfigDict(extra="forbid")

    key: str
    label: str
    score: float | None
    valid_count: int
    uncertain_count: int


class ScoreResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total: float | None
    dimensions: list[DimensionScore]
    counts: StatusCounts
    uncertain_count: int
    insufficient: bool
