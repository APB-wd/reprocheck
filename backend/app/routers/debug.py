"""仅用于本地调试的分句接口，由 settings.debug 控制开关。"""

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query

from ..config import Settings, get_settings
from ..schemas.sentences import DebugSentencesResponse, SentenceItem
from ..services.sentences import SentenceSplitError, split_sentences

router = APIRouter(prefix="/api/debug", tags=["debug"])

_PREFIX = {"caption": "CAPTION", "method": "METHOD"}


@router.get("/sentences", response_model=DebugSentencesResponse)
def debug_sentences(
    text: str = Query(..., description="待切分文本"),
    source: Literal["caption", "method"] = Query("caption"),
    settings: Settings = Depends(get_settings),
) -> DebugSentencesResponse:
    if not settings.debug:
        raise HTTPException(status_code=404, detail="调试接口未开启（DEBUG=false）。")

    try:
        parts = split_sentences(text)
    except SentenceSplitError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    prefix = _PREFIX[source]
    return DebugSentencesResponse(
        source=source,
        sentences=[
            SentenceItem(id=f"{prefix}-S{index}", text=part)
            for index, part in enumerate(parts, start=1)
        ],
    )
