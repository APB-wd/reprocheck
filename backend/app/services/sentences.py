"""3-A 分句：按中英文句末标点与换行切句，保留原文内容。

规则：
- 句末符：。！？!?… 以及英文句点 .（排除小数、常见缩写）
- 换行符单独作为切分点
- 句末符后的右引号 / 右括号归属前一句
- 不做同义改写、不做标点替换；只丢弃每句首尾空白
"""

import re

MAX_TEXT_LENGTH = 8000

_TERMINATORS = frozenset("。！？!?…")
_CLOSERS = frozenset("”’」』）)】》〉\"'")
_ABBREVIATIONS = frozenset(
    {
        "fig",
        "figs",
        "eq",
        "eqs",
        "ref",
        "refs",
        "no",
        "al",
        "vs",
        "e.g",
        "i.e",
        "approx",
        "ca",
        "cf",
        "dr",
        "prof",
    }
)
_TAIL_WORD = re.compile(r"([A-Za-z.]+)$")


class SentenceSplitError(ValueError):
    """分句失败：输入为一个错误状态，调用方应转为 4xx。"""


def _is_terminator(text: str, index: int) -> bool:
    char = text[index]
    if char in _TERMINATORS:
        return True
    if char != ".":
        return False
    if index + 1 < len(text) and text[index + 1].isdigit():
        return False
    if index > 0 and text[index - 1].isdigit():
        return False
    lookahead = index + 1
    while lookahead < len(text) and text[lookahead] in " \t":
        lookahead += 1
    if lookahead < len(text) and text[lookahead].isdigit():
        return False
    match = _TAIL_WORD.search(text[:index])
    if match and match.group(1).lower() in _ABBREVIATIONS:
        return False
    return True


def _split_raw(text: str) -> list[str]:
    segments: list[str] = []
    buffer: list[str] = []
    index = 0
    length = len(text)

    while index < length:
        char = text[index]

        if char == "\n":
            segments.append("".join(buffer))
            buffer = []
            index += 1
            continue

        buffer.append(char)

        if _is_terminator(text, index):
            index += 1
            if char == "…":
                while index < length and text[index] == "…":
                    buffer.append(text[index])
                    index += 1
            while index < length and text[index] in _CLOSERS:
                buffer.append(text[index])
                index += 1
            segments.append("".join(buffer))
            buffer = []
            continue

        index += 1

    if buffer:
        segments.append("".join(buffer))

    return segments


def _parts(text: str, field: str, allow_empty: bool) -> list[str]:
    if not text:
        if allow_empty:
            return []
        raise SentenceSplitError(f"{field}为空，无法分句。")
    if not text.strip():
        if allow_empty:
            return []
        raise SentenceSplitError(f"{field}只包含空白字符，无法分句。")
    if len(text) > MAX_TEXT_LENGTH:
        raise SentenceSplitError(
            f"{field}长度 {len(text)} 字，超过 {MAX_TEXT_LENGTH} 字上限，请缩短后重试。"
        )
    return [segment.strip() for segment in _split_raw(text) if segment.strip()]


def split_sentences(text: str) -> list[str]:
    """把一段文本切成句子，返回去掉首尾空白后的句子列表。"""
    return _parts(text, "文本", allow_empty=False)


def split_document(caption: str, method: str = ""):
    """把图注与实验方法分别切句并编号：CAPTION-S1… / METHOD-S1…。"""
    from ..schemas.sentences import DocumentSentences, SentenceItem

    caption_parts = _parts(caption, "图注", allow_empty=False)
    method_parts = _parts(method, "实验方法", allow_empty=True)

    return DocumentSentences(
        caption=[
            SentenceItem(id=f"CAPTION-S{index}", text=text)
            for index, text in enumerate(caption_parts, start=1)
        ],
        method=[
            SentenceItem(id=f"METHOD-S{index}", text=text)
            for index, text in enumerate(method_parts, start=1)
        ],
    )
