"""6-C 两次审计对比的响应模型。"""

from pydantic import BaseModel, ConfigDict

from .audit import Status


class CompareItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    prev_status: Status
    current_status: Status


class TotalDelta(BaseModel):
    model_config = ConfigDict(extra="forbid")

    current: float | None
    prev: float | None
    delta: float | None


class DimensionDelta(BaseModel):
    model_config = ConfigDict(extra="forbid")

    key: str
    label: str
    current: float | None
    prev: float | None
    delta: float | None


class ScoreDelta(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total: TotalDelta
    dimensions: list[DimensionDelta]


class CompareCounts(BaseModel):
    model_config = ConfigDict(extra="forbid")

    added_closed: int
    still_missing: int
    newly_missing: int


class MatchSummary(BaseModel):
    model_config = ConfigDict(extra="forbid")

    matched: int
    current_total: int
    prev_total: int
    ratio: float


class CompareResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    current_id: int
    prev_id: int
    score_delta: ScoreDelta
    detail_available: bool
    match: MatchSummary
    note: str | None = None
    counts: CompareCounts
    added_closed: list[CompareItem]
    still_missing: list[CompareItem]
    newly_missing: list[CompareItem]
