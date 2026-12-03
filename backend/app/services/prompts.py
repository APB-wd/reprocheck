"""Prompt：领域前缀 + 固定 JSON 结构 + 原文引用约束。

模板以中文字符数计均超过 800 字；v1 为 3-B 真实调用后修订的版本。
PROMPT_VERSION 是发布版本号（写入返回体与日志），TEMPLATE_VERSION 指向实际模板键。
"""

from typing import Literal

from ..config import get_settings
from .sentences import split_document

Domain = Literal["materials", "cs", "physics", "other"]

PROMPT_VERSION: str = get_settings().prompt_version
TEMPLATE_VERSION: str = "v1"

DOMAIN_LABELS: dict[str, str] = {
    "materials": "材料科学",
    "cs": "计算机科学",
    "physics": "物理实验",
    "other": "其他",
}

DOMAIN_KEYS: dict[str, str] = {label: key for key, label in DOMAIN_LABELS.items()}


def domain_key(label: str) -> str:
    """把中文领域名映射为 Prompt 前缀键。"""
    if label not in DOMAIN_KEYS:
        raise ValueError(f"未知领域：{label}")
    return DOMAIN_KEYS[label]


DOMAIN_GUIDES: dict[str, str] = {
    "materials": (
        "领域检查方向（材料科学）：制备方法与操作步骤；原料名称、纯度与配比；"
        "退火、烧结或沉积的温度、时间、升温速率与气氛；样品尺寸与预处理方式；"
        "表征手段及其关键参数，例如 XRD 的靶材与扫描范围、SEM 的加速电压；"
        "测试环境与重复次数。检查方向只是提示，输入中不适用的条目不输出，不要为了凑数量硬造要素。"
    ),
    "cs": (
        "领域检查方向（计算机科学）：数据集名称、版本与训练/验证/测试划分比例；"
        "预处理与数据增强方式；模型结构、层数与参数量；优化器、学习率、batch size 与训练轮数；"
        "评价指标及其计算方式；硬件环境与随机种子；baseline 与对比实验设置。"
        "检查方向只是提示，输入中不适用的条目不输出，不要为了凑数量硬造要素。"
    ),
    "physics": (
        "领域检查方向（物理实验）：实验装置与仪器型号；样品制备方式与几何尺寸；"
        "环境条件，包括温度、压力与湿度；测量参数，包括功率、频率与曝光时间；"
        "校准方式与误差范围；重复测量次数与统计方法。"
        "检查方向只是提示，输入中不适用的条目不输出，不要为了凑数量硬造要素。"
    ),
    "other": (
        "领域检查方向（通用）：输入材料及其来源；关键操作步骤与先后顺序；"
        "可量化的参数及其取值；实验或运行环境；评价方式与判定标准。"
        "检查方向只是提示，输入中不适用的条目不输出，不要为了凑数量硬造要素。"
    ),
}

_BASE_V0 = """你是科研论文图表复现信息审计助手。你的任务不是评价论文质量，也不是做同行评审，而是判断：只依据用户提供的「图注」与「实验方法」，另一位研究者能否知道这张图是怎么做出来的。

一、审计对象
只审计复现该图所必需的信息要素，例如实验条件、样品信息、测量参数、数据处理方式。与复现该图无关的内容不要输出。

二、字段定义
每条记录包含六个字段，缺一不可：
1. name：要素名称，简短明确，例如「退火温度」「数据集划分比例」「曝光时间」。
2. value：输入中该要素的实际取值；没有给出时写空字符串，不得猜测。
3. status：只能是 provided、partial、missing、uncertain 四者之一。
   - provided：输入中明确给出，且能引用具体原句。
   - partial：给出了但不完整，例如只给温度未给时间，或只给范围未给代表值。
   - missing：输入中完全没有提到。
   - uncertain：提到了但无法判断是否满足，例如表述含糊、指代不明。
4. importance：只能是 high、medium、low 三者之一，表示该要素对复现这张图的重要程度。
5. sentence_ids：支撑该判断的句子编号数组，编号必须来自输入中给出的 CAPTION-Sx 或 METHOD-Sx，不得虚构、不得越界。
6. evidence：从编号对应句子中原样摘录的文本，必须逐字一致，不得改写、不得拼接、不得省略中间内容；仅允许忽略句子首尾空白。

三、输出结构
必须输出严格 JSON，顶层结构固定为：
{"items":[{"name":"","value":"","status":"","importance":"","sentence_ids":[],"evidence":""}],"questions":[],"suggestions":[]}

四、数量与内容约束
1. items 数量控制在 3 到 12 条，只输出与复现该图直接相关的要素，不凑数、不重复。
2. questions 写作者需要补充回答的问题，每条一句话，可以点名对应要素。
3. suggestions 写对读者的操作建议，每条一句话，不得出现「复现成功率」「能否复现」等判断性表述。
4. 所有判断必须能在输入中找到依据；找不到依据时不要编造实验参数，也不要编造原文引用。

五、输出格式约束
不要输出 Markdown 代码块，不要输出解释、前言或后记，只输出一个 JSON 对象。JSON 必须能被标准解析器直接解析，键名与字符串一律使用双引号，不得包含注释与尾随逗号。

{domain_guide}

请开始审计，只输出 JSON。"""

PROMPT_VERSIONS: dict[str, str] = {
    "v0": _BASE_V0,
    "v1": _BASE_V0.replace(
        "6. evidence：从编号对应句子中原样摘录的文本，必须逐字一致，不得改写、不得拼接、不得省略中间内容；仅允许忽略句子首尾空白。",
        "6. evidence：必须完整复制 sentence_ids 中第一句的全文，逐字一致；不得只摘录片段，不得改写、不得拼接、不得省略中间内容；仅允许忽略句子首尾空白。",
    )
    .replace(
        "4. 所有判断必须能在输入中找到依据；找不到依据时不要编造实验参数，也不要编造原文引用。",
        "4. 所有判断必须能在输入中找到依据；找不到依据时不要编造实验参数，也不要编造原文引用。\n"
        "5. status 为 missing 的条目同样必须填写 sentence_ids 与 evidence：选择与该要素最相关、本应包含该信息的那一句完整原文作为依据，value 仍然留空。\n"
        "6. 若输入的图注与方法中没有任何一句与该要素相关，则不要输出该条目；不要用空数组或空字符串占位。\n"
        "7. sentence_ids 只允许包含 evidence 所对应的句子编号；一条 evidence 来自哪一句，就只写那一句的编号。",
    ),
}


def build_system_prompt(domain: str, version: str = "v0") -> str:
    """拼出指定领域与版本的系统提示词。"""
    if domain not in DOMAIN_LABELS:
        raise ValueError(f"未知领域：{domain}")
    if version not in PROMPT_VERSIONS:
        raise ValueError(f"未知提示词版本：{version}")
    return PROMPT_VERSIONS[version].replace("{domain_guide}", DOMAIN_GUIDES[domain])


def build_user_prompt(caption: str, method: str = "") -> str:
    """把带编号的句子拼成用户输入，供模型引用 sentence_ids。"""
    document = split_document(caption, method)

    lines: list[str] = ["【图注】"]
    lines.extend(f"[{item.id}] {item.text}" for item in document.caption)

    lines.append("")
    lines.append("【实验方法】")
    if document.method:
        lines.extend(f"[{item.id}] {item.text}" for item in document.method)
    else:
        lines.append("（未提供）")

    lines.append("")
    lines.append("请按系统要求完成审计，只输出 JSON。")
    return "\n".join(lines)


def build_messages(domain: str, caption: str, method: str = "", version: str = "v0") -> list[dict[str, str]]:
    """构造 OpenAI 兼容的 messages 数组。"""
    return [
        {"role": "system", "content": build_system_prompt(domain, version)},
        {"role": "user", "content": build_user_prompt(caption, method)},
    ]
