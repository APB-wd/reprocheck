"""4-A/4-E 证据校验：编号存在性 + 引用文本逐字比对。

规则来自 AGENTS §5，签名与文档保持一致：
- sentence_ids 每个 id 必须存在于当前输入的句子表中；
- evidence 必须与其中一句原文完全一致，仅允许首尾空白差异；
- evidence 不得为空，不得跨句拼接；
- 不满足任一条即降级为 uncertain，并写入原因。
"""

from ..schemas.audit import AuditItem
from ..schemas.sentences import SentenceItem

PASS = "通过"
FAIL = "证据校验失败"


def validate_evidence(
    item: AuditItem,
    caption_sentences: list[SentenceItem],
    method_sentences: list[SentenceItem],
) -> tuple[bool, str | None]:
    """返回 (是否通过, 失败原因)；不做模糊匹配、不做跨句拼接。"""
    sentences = {
        sentence.id: sentence.text for sentence in (*caption_sentences, *method_sentences)
    }

    if not item.sentence_ids:
        return False, "sentence_ids 为空"

    for sentence_id in item.sentence_ids:
        if sentence_id not in sentences:
            return False, f"句子 {sentence_id} 不存在"

    stripped = item.evidence.strip()
    if not stripped:
        return False, "证据文本为空"

    for sentence_id in item.sentence_ids:
        if stripped == sentences[sentence_id].strip():
            return True, None
    return False, "引用文本与原文不一致"
