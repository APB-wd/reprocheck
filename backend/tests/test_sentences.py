"""3-A 分句纯函数的单元测试。"""

import pytest

from app.services.sentences import (
    MAX_TEXT_LENGTH,
    SentenceSplitError,
    split_document,
    split_sentences,
)


def test_normal_chinese_sentences() -> None:
    text = "样品在 80 °C 下退火 2 h。随后自然冷却至室温！最后研磨成粉末？"
    assert split_sentences(text) == [
        "样品在 80 °C 下退火 2 h。",
        "随后自然冷却至室温！",
        "最后研磨成粉末？",
    ]


def test_newline_also_splits() -> None:
    text = "第一行没有标点\n第二行也没有\n第三行。"
    assert split_sentences(text) == ["第一行没有标点", "第二行也没有", "第三行。"]


def test_empty_string_raises() -> None:
    with pytest.raises(SentenceSplitError, match="为空"):
        split_sentences("")


def test_whitespace_only_raises() -> None:
    with pytest.raises(SentenceSplitError, match="空白"):
        split_sentences("  \n\t  ")


def test_single_sentence_without_punctuation() -> None:
    text = "本图展示不同退火温度下的 XRD 图谱"
    assert split_sentences(text) == [text]


def test_mixed_chinese_and_english() -> None:
    text = "The samples were annealed at 80 °C for 2 h. 随后进行 XRD 表征。Fig. 2 shows the results."
    parts = split_sentences(text)
    assert len(parts) == 3
    assert parts[1] == "随后进行 XRD 表征。"
    assert parts[2].startswith("Fig. 2")


def test_decimal_point_is_not_a_boundary() -> None:
    text = "准确率由 95.5% 提升至 97.2%。"
    assert split_sentences(text) == [text]


def test_abbreviation_point_is_not_a_boundary() -> None:
    text = "如 Fig. 3 所示，峰位发生明显移动。"
    assert split_sentences(text) == [text]


def test_period_before_number_is_not_a_boundary() -> None:
    text = "For details, see pp. 7-18 and the spectra at min. 5-6."
    assert split_sentences(text) == [text]


def test_closing_quote_belongs_to_previous_sentence() -> None:
    text = "作者指出「该方法有效。」随后验证。"
    assert split_sentences(text) == ["作者指出「该方法有效。」", "随后验证。"]


def test_ellipsis_stays_together() -> None:
    text = "结果如图 3 所示……随后讨论。"
    assert split_sentences(text) == ["结果如图 3 所示……", "随后讨论。"]


def test_too_long_raises() -> None:
    text = "a" * (MAX_TEXT_LENGTH + 1)
    with pytest.raises(SentenceSplitError, match="上限"):
        split_sentences(text)


def test_no_text_is_lost() -> None:
    text = "第一句。第二句！\n第三句"
    parts = split_sentences(text)
    assert "".join("".join(part.split()) for part in parts) == "".join(text.split())


def test_document_ids_are_sequential_per_source() -> None:
    result = split_document("第一句。第二句。", "先退火。再冷却。")
    assert [item.id for item in result.caption] == ["CAPTION-S1", "CAPTION-S2"]
    assert [item.id for item in result.method] == ["METHOD-S1", "METHOD-S2"]
    assert result.caption[0].text == "第一句。"


def test_document_method_can_be_empty() -> None:
    result = split_document("只有图注。", "")
    assert result.method == []
    assert len(result.caption) == 1
