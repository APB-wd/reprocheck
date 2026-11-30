"""分句相关的响应模型。"""

from typing import Literal

from pydantic import BaseModel


class SentenceItem(BaseModel):
    id: str
    text: str


class DocumentSentences(BaseModel):
    caption: list[SentenceItem]
    method: list[SentenceItem]


class DebugSentencesResponse(BaseModel):
    source: Literal["caption", "method"]
    sentences: list[SentenceItem]
