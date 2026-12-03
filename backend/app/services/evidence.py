"""4-A 证据校验：编号存在性 + 引用文本逐字比对。

规则来自 AGENTS §5：
- sentence_ids 每个 id 必须存在于当前输入的句子表中；
- evidence 必须与其中一句原文完全一致，仅允许首尾空白差异；
- 不满足任一条即降级为 uncertain，并写入原因。
"""

from .sentences import split_document

PASS = "通过"
FAIL = "证据校验失败"


def build_sentence_map(caption: str, method: str) -> dict[str, str]:
    """按与 Prompt 相同的切句规则建立 id → 原文映射。"""
    document = split_document(caption, method)
    return {item.id: item.text for item in (*document.caption, *document.method)}


def check_evidence(
    sentence_ids: list[str],
    evidence: str,
    sentences: dict[str, str],
) -> tuple[bool, str | None]:
    """返回 (是否通过, 失败原因)；不做模糊匹配、不做跨句拼接。"""
    if not sentence_ids:
        return False, "sentence_ids 为空"

    for sentence_id in sentence_ids:
        if sentence_id not in sentences:
            return False, f"句子 {sentence_id} 不存在"

    stripped = evidence.strip()
    if not stripped:
        return False, "证据文本为空"

    for sentence_id in sentence_ids:
        if stripped == sentences[sentence_id].strip():
            return True, None
    return False, "引用文本与原文不一致"
