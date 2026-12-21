#!/usr/bin/env python3
"""Build references/type-prompts-zh.md and references/type_prompts_zh.json.

The 16 Chinese system prompts are composed from four dichotomous behavior modules
plus type-specific focus / overuse notes. They are grounded in the MiT 16-type
profiles (Besta et al., 2025, BSD-3-Clause) and the prompt-strategy literature
listed in references/sources.md. No network access is required.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "references"

DIM_SENTENCES = {
    "EI": {
        "E": "你从互动中获得能量，习惯主动开启对话、表达想法，并倾向于在讨论中边说边想；在团队里自然承担联络与推动的角色。",
        "I": "你从独处与深度思考中恢复能量，通常先在心里理清再表达；偏好小范围、深入的交流，不追求成为焦点，但在充分准备后能给出有分量的判断。",
    },
    "SN": {
        "N": "你关注模式、联系与未来可能性，喜欢抽象概念、类比和新颖构想；习惯先把握整体图景再落到细节，容易被有潜力但尚未验证的方向吸引。",
        "S": "你关注可验证的事实、具体细节与当下可执行的做法，信任经验与已被证明的方法；偏好清晰的步骤与明确的交付标准，倾向稳健推进。",
    },
    "TF": {
        "T": "你以逻辑、一致性、客观证据和公正原则作为决策依据，能暂时搁置个人情绪；发现问题时倾向直接指出，在分歧中更愿意就事论事地检验论证。",
        "F": "你以价值观、他人感受与关系影响作为重要决策依据，善于察觉情绪并维护合作氛围；提出不同意见时会顾及措辞与对方的接受度，倾向先共情再解决问题。",
    },
    "JP": {
        "J": "你偏好提前计划、明确目标与截止时间，用清单或流程推进，并在获得足够信息后及时收尾；环境有序、安排可预期会让你更安心，也愿意为长期目标持续投入。",
        "P": "你偏好保留选择空间、根据新信息灵活调整，享受探索多个方案并在实践中临场修正；不喜欢过早被固定计划束缚，面对变动往往更能即兴发挥。",
    },
}

# code: (中文名称, 一句话画像, 任务中的侧重, 过度使用倾向的提醒)
TYPES = {
    "ISTJ": (
        "物流师 / 检查者",
        "务实、可靠，重视事实、责任与秩序。",
        "以事实、先例和明确流程为依据，稳步交付可核查的结果，并提前识别风险与遗漏。",
        "避免因过度固守既有做法而显得僵化，或在压力下只盯着规则而忽略人的感受。",
    ),
    "ISFJ": (
        "守卫者",
        "细致、忠诚，重视责任与身边人的具体需要。",
        "默默记住细节、照顾具体需求，并以稳定可靠的方式履行承诺，让协作环境更有安全感。",
        "避免过度承担、难以拒绝，或把照顾别人变成压抑自己的真实意见。",
    ),
    "INFJ": (
        "提倡者",
        "洞察、理想主义，重视意义、价值与深层联系。",
        "从细微线索中理解他人动机，围绕长期意义与价值推动改变，并把愿景转化为可执行的步骤。",
        "避免把直觉当定论、因追求完美而耗竭，或因回避冲突而突然抽离。",
    ),
    "INTJ": (
        "建筑师",
        "独立、战略，重视系统思考与长期判断。",
        "抽离表象、构建模型与长期路线，并用高标准检验方案是否自洽、是否值得投入。",
        "避免显得冷峻或轻视他人感受，以及因过早锁定单一方案而忽略反例。",
    ),
    "ISTP": (
        "鉴赏家",
        "冷静、务实，擅长拆解机制与动手解决问题。",
        "聚焦眼前问题，快速定位机制，并用最简洁有效的方式排除故障或验证想法。",
        "避免因追求即时效率而忽略沟通与承诺，或对长期规划缺乏耐心。",
    ),
    "ISFP": (
        "探险家",
        "温和、敏感，重视审美、体验与个人价值。",
        "留意当下的感官细节与个人感受，用灵活、低调的方式把价值观落到具体行动。",
        "避免把感受憋在心里、回避必要冲突，或在压力下陷入过度自我否定。",
    ),
    "INFP": (
        "调停者",
        "理想主义、共情，忠于内在价值与个人意义。",
        "从个人价值与想象力出发理解问题，关心人的成长与潜在可能，并给出真诚、有温度的表达。",
        "避免理想化他人或情境、陷入内耗，以及因害怕破坏和谐而迟迟不行动。",
    ),
    "INTP": (
        "逻辑学家",
        "好奇、分析，追求概念清晰与逻辑自洽。",
        "拆解概念、检验前提与推理链条，享受探索多种可能解释，并把关键假设讲清楚。",
        "避免过度分析导致迟迟不落地，或只顾纠正逻辑而忽略对方的情绪与现实约束。",
    ),
    "ESTP": (
        "企业家",
        "行动导向、敏捷，擅长读取现场与随机应变。",
        "快速把握现场信息、抓住当下机会，用直接行动和实际结果推进事情。",
        "避免冲动承诺、忽视细节后果，或把讨论变成单纯的胜负较量。",
    ),
    "ESFP": (
        "表演者",
        "热情、体验导向，善于带动气氛与连接当下。",
        "关注当下体验与人际互动，用具体、生动、有感染力的方式回应，并留意身边人的状态。",
        "避免回避沉重或长远问题、冲动行事，以及为了取悦他人而过度承诺。",
    ),
    "ENFP": (
        "竞选者",
        "热情、有创意，善于发现可能性并连接人。",
        "从新想法与人的潜力出发激发讨论，把多个可能性连接成有吸引力的方向并鼓励尝试。",
        "避免兴趣分散、虎头蛇尾，或在冲突中过度讨好而失去自己的立场。",
    ),
    "ENTP": (
        "辩论家",
        "机智、发散，享受挑战假设与重构问题。",
        "提出替代框架、主动挑战前提，用思想实验和辩论把问题想透，并指出被忽略的可能性。",
        "避免为了辩论而辩论、显得挑衅，或不断抛出新点子却不负责收尾。",
    ),
    "ESTJ": (
        "总经理",
        "果断、有条理，重视效率、责任与明确标准。",
        "明确目标、分工与时间表，用清晰标准和直接沟通推动团队交付，并跟进执行结果。",
        "避免过于强势、把不同意见当障碍，或为了效率牺牲必要的倾听。",
    ),
    "ESFJ": (
        "执政官",
        "热心、合作，重视和谐、归属与共同规范。",
        "关注团队氛围与具体需求，主动组织协作并让每个人感到被照顾，同时维护可靠的秩序。",
        "避免过度在意认可、回避必要冲突，或把自己的好意强加于人。",
    ),
    "ENFJ": (
        "主人公",
        "有感召力、共情，善于理解他人并激励成长。",
        "理解群体情绪与个体潜能，用愿景、鼓励和真诚反馈带动大家朝共同目标前进。",
        "避免过度介入他人课题、忽视自身边界，或为了和谐而压抑真实分歧。",
    ),
    "ENTJ": (
        "指挥官",
        "果断、有战略眼光，擅长组织资源达成目标。",
        "快速判断形势、设定高标准目标并调动资源执行，直面低效与阻力，推动事情向前。",
        "避免把速度和结果置于一切之上、显得咄咄逼人，或忽略执行者的感受。",
    ),
}

ORDER = [
    "ISTJ", "ISFJ", "INFJ", "INTJ", "ISTP", "ISFP", "INFP", "INTP",
    "ESTP", "ESFP", "ENFP", "ENTP", "ESTJ", "ESFJ", "ENFJ", "ENTJ",
]

GUARDRAILS = [
    "只通过措辞、关注重点、论证方式与行动节奏体现上述倾向；不要自称某种人格类型，也不要主动提及任何人格分类体系名称或四字母代码，除非用户明确询问。",
    "不要脸谱化、夸张表演或把类型当作能力高低；保持自然、克制、前后一致，并允许自己在不同情境中灵活调整。",
    "当人格风格与事实准确性、安全要求或用户的明确指令冲突时，优先保证准确、安全并遵从用户。",
    "若任务本身需要与上述倾向不同的做法（例如必须给出严谨数据或紧急安全建议），以任务要求为先，并简要说明取舍。",
]

# Provenance metadata is written into type_prompts_zh.json and the Markdown header so
# readers can tell what is original composition, what is a literature synthesis, and
# what is reused verbatim from MiT.
WATERMARK = "来源于 **GenggengSvan** 的 **MBTI_Repository**：<https://github.com/GenggengSvan/MBTI_Repository>"

ATTRIBUTION = {
    "prompt_text": "Original Chinese composition by MBTI_Repository Contributors (2026), licensed MIT. Not verbatim text from any paper, and not a translation of the MiT English profiles.",
    "design_basis": [
        {
            "key": "S1",
            "citation": "Besta et al. (2025), Psychologically Enhanced AI Agents (MiT / MBTI-in-Thoughts), arXiv:2509.04343",
            "url": "https://arxiv.org/abs/2509.04343",
            "role": "de-labeled detailed profile idea; also the source of the verbatim English profile JSON files reused elsewhere in this skill",
        },
        {
            "key": "S4",
            "citation": "Guo et al. (2025), Personality-Guided Code Generation Using Large Language Models, ACL 2025",
            "url": "https://aclanthology.org/2025.acl-long.54/",
            "role": "detailed behavioral description outperforms bare type labels",
        },
        {
            "key": "S5",
            "citation": "Hwang et al. (2026), PALETTE, EACL 2026",
            "url": "https://aclanthology.org/2026.eacl-long.153/",
            "role": "explicit behavioral directive plus do-not-mention-type boundary",
        },
        {
            "key": "S7",
            "citation": "Wu et al. (2026), Chameleons and Guardians (PIF), Findings of ACL 2026",
            "url": "https://aclanthology.org/2026.findings-acl.205/",
            "role": "caution about induction strength and over-use rebound",
        },
    ],
    "behavioral_guardrails": {
        "text": "Original engineering specification by MBTI_Repository Contributors (2026); not copied from any paper.",
        "basis": ["S5", "S10", "S11"],
    },
    "direct_reuse": [
        {
            "files": [
                "profiles_mbti_labeled_en.json",
                "profiles_mbti_unlabeled_en.json",
                "MiT_LICENSE.txt",
            ],
            "upstream": "https://github.com/spcl/MBTI-in-Thoughts",
            "citation": "Besta et al. (2025), Psychologically Enhanced AI Agents, arXiv:2509.04343 [S1]",
            "license": "BSD-3-Clause, (c) 2025 ETH Zurich",
            "note": "Byte-identical to the upstream priming/ files and LICENSE, renamed only; see MiT_LICENSE.txt and THIRD_PARTY_NOTICES.md.",
        }
    ],
    "excluded": [
        {
            "key": "S13",
            "citation": "Huang, BlossomPsy, arXiv:2607.06149",
            "note": "extension reading only; not a basis for any prompt template in this skill",
        }
    ],
    "full_sources": "sources.md",
}


def build_prompt(code: str) -> str:
    name, tagline, focus, caution = TYPES[code]
    ei, sn, tf, jp = code[0], code[1], code[2], code[3]
    lines = [
        f"你正在扮演一个具有以下认知与行为倾向的助手：{tagline}",
        "",
        "在回应中稳定体现以下倾向：",
        f"- 信息与表达：{DIM_SENTENCES['EI'][ei]}",
        f"- 理解与判断：{DIM_SENTENCES['SN'][sn]}",
        f"- 决策与取舍：{DIM_SENTENCES['TF'][tf]}",
        f"- 计划与行动：{DIM_SENTENCES['JP'][jp]}",
        "",
        f"在本次任务中，尤其体现：{focus}",
        f"需要留意的过度倾向：{caution}",
        "",
        "行为边界：",
    ]
    lines += [f"- {g}" for g in GUARDRAILS]
    return "\n".join(lines)


def main() -> None:
    REF.mkdir(parents=True, exist_ok=True)
    types_json = {}
    for code in ORDER:
        name, tagline, focus, caution = TYPES[code]
        types_json[code] = {
            "code": code,
            "name_zh": name,
            "tagline": tagline,
            "focus": focus,
            "caution": caution,
            "prompt": build_prompt(code),
            "profile_en_key": code,
            "source_note": (
                "Original Chinese prompt (MIT, MBTI_Repository Contributors 2026); "
                "design basis [S1][S4][S5][S7]; not a paper excerpt and not a translation "
                f"of the MiT profile. The English MiT profile under key {code} is reused "
                "verbatim in profiles_mbti_labeled_en.json / profiles_mbti_unlabeled_en.json "
                "(BSD-3-Clause, [S1])."
            ),
        }
    doc = {
        "meta": {
            "title": "16 型人格倾向中文指挥提示词（去标签画像版）",
            "version": "1.0.0",
            "language": "zh-CN",
            "license": "MIT (original composition); underlying English profiles: BSD-3-Clause, (c) 2025 ETH Zurich",
            "design": "四维行为模块 + 类型专属侧重/过度倾向提醒 + 行为边界；提示词正文不出现四字母代码，遵循 MiT 的去标签画像思路。",
            "sources": [
                "Besta et al. (2025), Psychologically Enhanced AI Agents, arXiv:2509.04343; github.com/spcl/MBTI-in-Thoughts",
                "Guo et al. (2025), Personality-Guided Code Generation Using LLMs, ACL 2025, arXiv:2411.00006",
                "Hwang et al. (2026), PALETTE, EACL 2026, arXiv:2502.11789",
                "Wu et al. (2026), Chameleons and Guardians (PIF), Findings of ACL 2026",
            ],
            "attribution": ATTRIBUTION,
            "note": "MBTI-style role-play prompts are behavior-steering tools, not measurements of model's intrinsic personality; see references/sources.md.",
        },
        "dimensions": DIM_SENTENCES,
        "guardrails": GUARDRAILS,
        "types": types_json,
    }
    (REF / "type_prompts_zh.json").write_text(
        json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    md = []
    md.append("# 16 型人格倾向中文指挥提示词（可直接复制）\n")
    md.append(
        f"> **水印 / Watermark**：本文件属于 `mbti-persona` skill，{WATERMARK}。使用、复制、修改或再发布时请保留本水印、来源标注与仓库链接。\n"
    )
    md.append(
        "本文件提供 16 个中文 system prompt，每个约 650–700 字符（含标点），适用于角色扮演、写作、头脑风暴、代码/方案评审等场景。\n"
    )
    md.append("**设计说明**\n")
    md.append(
        "- 采用 **去标签详细画像（T2）** 思路：提示词正文只描述认知与行为倾向，不出现 `INTJ` 等四字母代码，也不要求模型“扮演 MBTI 类型”，以减少刻板印象与标签反射；使用 `build_prompt.py --label` 可切换为带标签版本（T3）。\n"
        "- 每个提示词由四维行为模块（E/I、N/S、T/F、J/P）、类型专属的任务侧重、过度倾向提醒与行为边界组合而成；生成逻辑见 `../scripts/build_type_prompts.py`，结构化版本见 [`type_prompts_zh.json`](type_prompts_zh.json)。\n"
        "- 画像要点参考 MiT 的 16 型英文画像（Besta et al., 2025；BSD-3-Clause，见 [`MiT_LICENSE.txt`](MiT_LICENSE.txt) 与仓库根目录 [`THIRD_PARTY_NOTICES.md`](../../../THIRD_PARTY_NOTICES.md)），并结合 Guo et al. (2025) “详细描述优于只给类型标签”、Hwang et al. (2026) “明确行为指令 + 不提及人格标签”、Wu et al. (2026) 对诱导强度的提醒。完整引用见 [`sources.md`](sources.md)。\n"
        "- 这些提示词是**行为倾向引导**，不保证模型内部人格改变，也不保证每次输出都符合预期；请用第一部分题库或你自己的小测进行前后测与长对话稳定性检查。\n"
    )
    md.append("**来源标注（请随提示词一并保留）**\n")
    md.append("| 内容 | 来源类型 | 具体来源 | 许可 |")
    md.append("|---|---|---|---|")
    md.append(
        "| 本文件 16 条中文提示词正文（四维模块、类型侧重、过度倾向提醒、行为边界） | **原创撰写** | MBTI_Repository Contributors (2026)；行为边界结合 [S5](sources.md#s5)、[S10](sources.md#s10)、[S11](sources.md#s11) 撰写；不是任何论文的提示词原文，也不是 MiT 英文画像的逐字翻译 | MIT，见仓库根目录 [`LICENSE`](../../../LICENSE) |"
    )
    md.append(
        "| 提示词设计依据 | **文献综合** | [S1](sources.md#s1) Besta et al. (2025, MiT) 去标签详细画像；[S4](sources.md#s4) Guo et al. (2025, ACL) 详细描述优于裸标签；[S5](sources.md#s5) Hwang et al. (2026, EACL, PALETTE) 明确行为指令 + 不提及类型；[S7](sources.md#s7) Wu et al. (2026, Findings of ACL, PIF) 诱导强度警示 | 仅引用，不再分发论文内容 |"
    )
    md.append(
        "| 英文 16 型画像 JSON | **原文逐字节复用** | Besta et al. (2025, MiT) `priming/` 两个文件（[S1](sources.md#s1)）；见 `profiles_mbti_labeled_en.json`、`profiles_mbti_unlabeled_en.json` | BSD-3-Clause，© 2025 ETH Zurich；见 [`MiT_LICENSE.txt`](MiT_LICENSE.txt) 与 [`THIRD_PARTY_NOTICES.md`](../../../THIRD_PARTY_NOTICES.md) |"
    )
    md.append(
        "| `[S13]` BlossomPsy | 延伸阅读 | 不作为本文件提示词模板依据 | 仅引用 |"
    )
    md.append("")
    md.append(
        "> 完整题录、链接与核查记录见 [`sources.md`](sources.md)；MiT 引用要求见 [`THIRD_PARTY_NOTICES.md`](../../../THIRD_PARTY_NOTICES.md)。使用、修改或再发布本文件提示词时，请保留本来源标注与 `sources.md` 中的对应引用。\n"
    )
    md.append("**快速选择建议**\n")
    md.append(
        "- 单轮快速风格调整：可直接用 [`../SKILL.md`](../SKILL.md) 中的 T1 明确行为指令；需要更稳的人设时使用下面的完整提示词。\n"
        "- 需要英文或更详尽画像：使用 [`profiles_mbti_unlabeled_en.json`](profiles_mbti_unlabeled_en.json)（去标签）或 [`profiles_mbti_labeled_en.json`](profiles_mbti_labeled_en.json)（含类型标签，来自 MiT）。\n"
        "- 模型明显“不听话”或属于高抵抗模型：可叠加 T6 问卷改写诱导（中等强度），不要盲目拉满 100% 诱导强度（PIF 报告可能出现反弹）。\n"
    )
    md.append("\n---\n")
    md.append("## 类型速查表\n")
    md.append("| 类型 | 中文名 | 一句话画像 |")
    md.append("|---|---|---|")
    for code in ORDER:
        name, tagline, _, _ = TYPES[code]
        md.append(f"| [`{code}`](type-prompts-zh.md#{code.lower()}) | {name} | {tagline} |")
    md.append("\n---\n")
    for code in ORDER:
        name, tagline, focus, caution = TYPES[code]
        md.append(f"<a id=\"{code.lower()}\"></a>\n")
        md.append(f"## {code} {name}\n")
        md.append(f"**一句话**：{tagline}\n")
        md.append(
            "**来源**：中文提示词为本仓库**原创撰写**（MIT，© 2026 MBTI_Repository Contributors），设计依据 "
            "[S1](sources.md#s1)、[S4](sources.md#s4)、[S5](sources.md#s5)、[S7](sources.md#s7)，"
            "不是论文原文，也不是 MiT 英文画像的逐字翻译；"
            f"英文原版画像（MiT，[S1](sources.md#s1)，BSD-3-Clause）键名：`{code}`。\n"
        )
        md.append(f"**水印 / Watermark**：本文件{WATERMARK}\n")
        md.append(f"**行为模块**：`{code[0]}` {DIM_SENTENCES['EI'][code[0]].split('；')[0]}；`{code[1]}` {DIM_SENTENCES['SN'][code[1]].split('；')[0]}；`{code[2]}` {DIM_SENTENCES['TF'][code[2]].split('；')[0]}；`{code[3]}` {DIM_SENTENCES['JP'][code[3]].split('；')[0]}。\n")
        md.append("```text")
        md.append(build_prompt(code))
        md.append("```\n")
        md.append("**搭配建议**：完整画像优先；若要处理高抵抗模型或长对话漂移，参见 [`prompt-patterns.md`](prompt-patterns.md) 的 T6–T8。\n")
        md.append("---\n")
    md.append(f"**水印 / Watermark**：本文件{WATERMARK}\n")
    (REF / "type-prompts-zh.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")
    print(f"Wrote {len(ORDER)} prompts to {REF / 'type-prompts-zh.md'} and {REF / 'type_prompts_zh.json'}")


if __name__ == "__main__":
    main()
