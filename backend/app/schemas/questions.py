"""5-C 作者追问清单的响应模型。"""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

QuestionStatus = Literal["missing", "partial"]


class BoundQuestion(BaseModel):
    model_config = ConfigDict(extra="forbid")

    item_name: str
    status: QuestionStatus
    evidence: str
    sentence_ids: list[str]
    question: str


class QuestionsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    audit_id: int
    round: int
    items: list[BoundQuestion]


class QuestionsRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    round: int = Field(default=0, ge=0)
