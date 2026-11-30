"""3-B Prompt 模板与用户输入的测试。"""

import pytest

from app.services.prompts import (
    DOMAIN_GUIDES,
    DOMAIN_LABELS,
    build_messages,
    build_system_prompt,
    build_user_prompt,
)


@pytest.mark.parametrize("domain", list(DOMAIN_LABELS))
def test_system_prompt_is_long_enough(domain: str) -> None:
    prompt = build_system_prompt(domain, "v0")
    assert len(prompt) > 800
    assert DOMAIN_GUIDES[domain] in prompt
    assert "只输出 JSON" in prompt


def test_unknown_domain_or_version_raises() -> None:
    with pytest.raises(ValueError):
        build_system_prompt("biology", "v0")
    with pytest.raises(ValueError):
        build_system_prompt("other", "v9")


def test_user_prompt_contains_sentence_ids() -> None:
    prompt = build_user_prompt("第一句。第二句。", "先退火。再冷却。")
    assert "[CAPTION-S1] 第一句。" in prompt
    assert "[CAPTION-S2] 第二句。" in prompt
    assert "[METHOD-S1] 先退火。" in prompt


def test_user_prompt_marks_missing_method() -> None:
    prompt = build_user_prompt("只有图注。", "")
    assert "【实验方法】" in prompt
    assert "（未提供）" in prompt


def test_build_messages_roles() -> None:
    messages = build_messages("materials", "图注。", "方法。")
    assert [message["role"] for message in messages] == ["system", "user"]


def test_v1_requires_evidence_for_missing_items() -> None:
    prompt = build_system_prompt("materials", "v1")
    assert len(prompt) > 800
    assert "status 为 missing 的条目同样必须填写 sentence_ids 与 evidence" in prompt
    assert "必须完整复制 sentence_ids 中第一句的全文" in prompt
    assert "不要用空数组或空字符串占位" in prompt
