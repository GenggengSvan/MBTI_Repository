# MBTI Repository：16 型人格评估题库 × 提示词 Skill × 研究结果汇编

一个面向中文用户、来源可追溯、可复现的开源仓库，包含三部分核心资产与第四部分多模型实测记录：

| 部分 | 内容 | 入口 |
|---|---|---|
| **第一部分** | 原创双语（中 / English）72 题 MBTI 风格评估题库（核心 60 题 + 身份 12 题）、透明计分器、示例与 22 项单元测试 | [`01_question_bank/`](01_question_bank/README.md) |
| **第二部分** | 可安装的 agent skill **`mbti-persona`**：16 条中文去标签 system prompt、MiT 16 型英文画像、T0–T8 证据化提示词模式、前后测汇总脚本、来源论文 `[S1]`–`[S13]` | [`02_skill/mbti-persona/SKILL.md`](02_skill/mbti-persona/SKILL.md) |
| **第三部分** | 原创中文研究结果汇编：逐领域证据矩阵、提示控制与模型差异、方法学与限制、13 张论文卡（`[S1]`–`[S13]`，其中 `[S12]` 仅摘要、`[S13]` 仅延伸阅读）与 `findings.json` | [`03_research_findings/README.md`](03_research_findings/README.md) |
| **第四部分** | 十六模型实测记录：原八模型 GLM-5.2、GLM-5.3 与 6 个 DeepSeek 版本（V4-Flash-0731、V4-Pro、V4-Pro-0813、V4.1-Flash、V4.1-Flash-1017、V4.1-Flash-1214），以及新增八模型 Qwen4-Max、Qwen3.8-Max、Kimi-K3、Kimi-K2.6、MiniMax-M4、MiniMax-M3.1-Flash、GPT-6.2-Sol、GPT-6.1-Sol，分别用第二部分 16 条中文人格提示词完成第一部分 72 题，逐次计分并汇总“目标人格 → 实测人格”矩阵、原始作答、复现脚本与局限 | [`04_glm52_persona_test/README.md`](04_glm52_persona_test/README.md) |

前三部分可以独立使用，也能组成闭环：**用第一部分自评或做基线 → 用第二部分生成人格提示词 → 固定条件重复作答 → 用计分器与汇总脚本检查提示是否起效、是否只是顺从自我描述作答；第三部分提供跨论文的证据核对、机制解释与引用边界，避免把单篇论文的结论当成普适规律**。第四部分把这一闭环跑在十六个请求模型上：原八模型 `glm-5.2`、`glm-5.3`、`deepseek-v4-flash-0731`、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`、`deepseek-v4.1-flash-1214`，以及新增八模型 `qwen4-max`、`qwen3.8-max`、`kimi-k3`、`kimi-k2.6`、`minimax-m4-official`、`minimax-m3.1-flash-official`、`gpt-6.2-sol`、`gpt-6.1-sol`：在同一网关与同一份 72 题问卷下，用 16 条人格提示词驱动它们作答，共 1872 个任务全部成功，并公开全部原始作答、计分结果与可复现脚本。

> **重要声明**：本仓库是独立的教育、自我探索与提示词工程实验项目，**不是官方 MBTI 测评**，与 The Myers-Briggs Company、Myers & Briggs Foundation、NERIS、16Personalities 及 MiT 作者团队均无关联，也未获其背书。题库未建立常模、信度与效度证据，不能用于临床诊断、招聘筛选或其他高风险决策。LLM 自评结果只反映提示下的答题倾向，不能据此断言模型拥有稳定人格。

## 目录结构

```text
.
├── README.md                     # 本文件
├── LICENSE                       # 原创内容：MIT License（© 2026 MBTI_Repository Contributors）
├── THIRD_PARTY_NOTICES.md        # MiT 画像 BSD-3-Clause 全文、引用要求、商标与非关联声明
├── .gitignore
├── 01_question_bank/             # 第一部分：原创 72 题双语题库 + 计分 + 测试
│   ├── README.md
│   ├── SOURCES.md                # 外部题库调研与版权判断（为何不直接搬运 16Personalities 题目）
│   ├── data/
│   │   ├── questions.csv         # 72 题题库
│   │   ├── questions.json        # 同内容 JSON（含元数据与计分说明）
│   │   └── answer_template.csv   # 空白作答模板
│   ├── scoring/score.py          # 零依赖计分器（交互式 / JSON / CSV / 文本 / JSON 输出）
│   ├── examples/                 # 示例作答（INFJ-A 与仅核心 60 题版）
│   └── tests/test_score.py       # 22 项测试
├── 02_skill/                     # 第二部分：提示词 skill
│   ├── README.md                 # 安装、快速使用、许可
│   └── mbti-persona/
│       ├── SKILL.md              # skill 入口（工作流、模式表、16 型索引、边界、引用）
│       ├── references/
│       │   ├── type-prompts-zh.md / type_prompts_zh.json   # 16 条中文去标签提示词
│       │   ├── prompt-patterns.md                          # T0–T8 模式、模板、证据与局限
│       │   ├── sources.md                                  # [S1]–[S13] 来源与引用要求
│       │   ├── profiles_mbti_labeled_en.json               # MiT 带标签英文画像（BSD-3-Clause）
│       │   ├── profiles_mbti_unlabeled_en.json             # MiT 去标签英文画像（BSD-3-Clause）
│       │   └── MiT_LICENSE.txt
│       ├── scripts/
│       │   ├── build_prompt.py        # 提示词生成 CLI
│       │   ├── build_type_prompts.py  # 生成 16 条中文提示词
│       │   └── summarize_runs.py      # 前后测多轮汇总（T7）
│       └── tests/test_skill.py
├── 03_research_findings/         # 第三部分：原创中文研究结果汇编
│   ├── README.md                 # 总览、证据分级、速查表与文档导航
│   ├── personality-by-domain.md  # 逐领域证据矩阵
│   ├── prompt-control-and-model-differences.md  # 提示控制与模型差异
│   ├── methodology-and-limitations.md           # 证据审计、指标解释与引用边界
│   ├── findings.json             # 机器可读索引
│   ├── papers/S1.md … S13.md     # 13 张论文卡
│   └── tests/test_findings.py    # 第三部分回归与边界测试
└── 04_glm52_persona_test/        # 第四部分：十六模型 × 16 型提示词 × 72 题实测（目录名保留历史兼容）
    ├── README.md                 # 十六模型协议、跨模型结果矩阵、解释与局限
    ├── sn-directionality-analysis.md # 英文推测性分析（仅覆盖原八模型的 S→N 偏离，不含新增八模型）
    ├── results.json              # GLM-5.2 机器可读结果（顶层保留以兼容旧链接）
    ├── results.csv               # GLM-5.2 逐条件汇总表
    ├── runs.csv                  # GLM-5.2 逐次作答计分摘要
    ├── raw_runs.jsonl            # GLM-5.2 逐次原始回答、解析答案、计分与响应元数据
    ├── models/
    │   ├── glm-5.3/              # GLM-5.3（results.json / results.csv / runs.csv / raw_runs.jsonl）
    │   ├── deepseek-v4-flash-0731/
    │   ├── deepseek-v4-pro/
    │   ├── deepseek-v4-pro-0813/
    │   ├── deepseek-v4.1-flash/
    │   ├── deepseek-v4.1-flash-1017/
    │   ├── deepseek-v4.1-flash-1214/
    │   ├── qwen4-max/
    │   ├── qwen3.8-max/
    │   ├── kimi-k3/
    │   ├── kimi-k2.6/
    │   ├── minimax-m4-official/
    │   ├── minimax-m3.1-flash-official/
    │   ├── gpt-6.2-sol/
    │   └── gpt-6.1-sol/
    ├── scripts/run_experiment.py # 可复现实验执行脚本（支持 --model/--title/--resume，凭据不落盘）
    ├── scripts/analyze_sn_directionality.py # 复现英文推测性分析的描述性统计（只覆盖原八模型，只读已提交数据）
    └── tests/test_experiment.py  # 第四部分离线回归测试（覆盖十六模型）
```

## 快速开始

环境要求：**Python 3.9+**，所有脚本只用标准库，无需 `pip install`。以下命令默认在**仓库根目录**执行。

### A. 只要提示词（第二部分）

**方式 1：直接复制**

打开 [`02_skill/mbti-persona/references/type-prompts-zh.md`](02_skill/mbti-persona/references/type-prompts-zh.md)，选择类型并复制 `text` 代码块（每条约 650–700 字符，正文不出现四字母代码或 “MBTI”，自带行为边界；文件头与每个类型条目均附**来源标注**：中文提示词为本仓库原创撰写，设计依据 `[S1][S4][S5][S7]`，并非论文原文或 MiT 翻译）：

[ISTJ](02_skill/mbti-persona/references/type-prompts-zh.md#istj) · [ISFJ](02_skill/mbti-persona/references/type-prompts-zh.md#isfj) · [INFJ](02_skill/mbti-persona/references/type-prompts-zh.md#infj) · [INTJ](02_skill/mbti-persona/references/type-prompts-zh.md#intj) · [ISTP](02_skill/mbti-persona/references/type-prompts-zh.md#istp) · [ISFP](02_skill/mbti-persona/references/type-prompts-zh.md#isfp) · [INFP](02_skill/mbti-persona/references/type-prompts-zh.md#infp) · [INTP](02_skill/mbti-persona/references/type-prompts-zh.md#intp) · [ESTP](02_skill/mbti-persona/references/type-prompts-zh.md#estp) · [ESFP](02_skill/mbti-persona/references/type-prompts-zh.md#esfp) · [ENFP](02_skill/mbti-persona/references/type-prompts-zh.md#enfp) · [ENTP](02_skill/mbti-persona/references/type-prompts-zh.md#entp) · [ESTJ](02_skill/mbti-persona/references/type-prompts-zh.md#estj) · [ESFJ](02_skill/mbti-persona/references/type-prompts-zh.md#esfj) · [ENFJ](02_skill/mbti-persona/references/type-prompts-zh.md#enfj) · [ENTJ](02_skill/mbti-persona/references/type-prompts-zh.md#entj)

**方式 2：用 builder 按模式生成**（支持中文 / 英文、去标签 / 带标签、角色叠加、少样本、改写问卷诱导）：

```bash
# 默认推荐：中文去标签详细画像 + 明确行为指令（T2 + T1）
python3 02_skill/mbti-persona/scripts/build_prompt.py --type INTJ --pattern profile+directive --lang zh --out prompt_intj.txt

# 英文带标签 MiT 画像（T3）；省略 --out 则打印到终端
python3 02_skill/mbti-persona/scripts/build_prompt.py --type ENFP --pattern profile --lang en --label

# 角色 + 人格（T4）
python3 02_skill/mbti-persona/scripts/build_prompt.py --type ISTJ --pattern profile+directive --lang zh \
  --role "代码审查员" --task "审查并发缓存模块的 PR" --out reviewer.txt

# 列出类型代码 / 查看全部参数
python3 02_skill/mbti-persona/scripts/build_prompt.py --list-types
python3 02_skill/mbti-persona/scripts/build_prompt.py --help
```

**方式 3：安装为 agent skill**

把 `02_skill/mbti-persona/` 整个目录复制到 OpenCode 的全局 `~/.config/opencode/skills/mbti-persona/` 或项目 `.opencode/skills/mbti-persona/`；其他支持 `SKILL.md` 的客户端（如 Claude Code 的 `~/.claude/skills/`）也可使用。详见 [`02_skill/README.md`](02_skill/README.md)。

### B. 做题与计分（第一部分）

```bash
# 交互式作答（72 题完整版，结果形如 INFJ-A；--module core 只做核心 60 题）
python3 01_question_bank/scoring/score.py --interactive --lang zh --module all --save-answers my_answers.json

# 给示例作答计分（预期：INFJ / INFJ-A）
python3 01_question_bank/scoring/score.py --answers 01_question_bank/examples/sample_answers.json

# 输出 JSON（可用于第二部分前后测汇总）
python3 01_question_bank/scoring/score.py --answers 01_question_bank/examples/sample_answers.json --format json
```

题库字段、计分公式、输入格式与设计说明见 [`01_question_bank/README.md`](01_question_bank/README.md)；外部题库调研与版权判断见 [`01_question_bank/SOURCES.md`](01_question_bank/SOURCES.md)。

### C. 前后测汇总（T7）

把多次作答按 `answers_<condition>_<run>.json`（或 `.csv`）命名放入 `runs/`，然后：

```bash
python3 02_skill/mbti-persona/scripts/summarize_runs.py --dir runs/ --baseline baseline --target INFJ-A
```

输出各条件的类型分布、五个维度的均值 / 最小 / 最大 / 范围 / 样本标准差、倾向计数、相对基线偏移、目标维度匹配率与 4 字母/完整类型精确匹配率。也可用 `--run CONDITION=PATH` 直接汇总 `score.py --format json` 的预得分文件。完整验证协议（固定条件、对照、题序/选项顺序扰动、任务质量与安全测试）见 [`prompt-patterns.md#t7`](02_skill/mbti-persona/references/prompt-patterns.md#t7)。

### D. 阅读第三部分（研究结果汇编）

第三部分把 `[S1]`–`[S13]` 的研究设定、数值、模型差异与限制整理为**原创中文综合**，不复制论文正文、表格或图片：

- [`03_research_findings/README.md`](03_research_findings/README.md)：总览、证据分级、13 篇速查表与文档导航；
- [`personality-by-domain.md`](03_research_findings/personality-by-domain.md)：逐领域证据矩阵，说明“哪型在哪个领域更强”能说到什么程度；
- [`prompt-control-and-model-differences.md`](03_research_findings/prompt-control-and-model-differences.md)：T0–T8 提示控制的证据强弱、模型差异与机制；
- [`methodology-and-limitations.md`](03_research_findings/methodology-and-limitations.md)：指标含义、证据审计与引用禁忌；
- `03_research_findings/papers/S1.md`–`S13.md` 与 [`findings.json`](03_research_findings/findings.json)：13 张论文卡与机器可读索引。

边界：`[S12]` 仅有摘要，不引用任何未见于摘要的数值或实验细节；`[S13]` 是测评系统延伸阅读，不作为提示控制、领域能力、能力排名或提示词模板依据。所有数值与结论都应回到原文核对。

### E. 查看第四部分（多模型实测）

第四部分记录十六个请求模型的可复现多模型实测。**原八模型**：**GLM-5.2**（`glm-5.2`）、**GLM-5.3**（`glm-5.3`）与 6 个 DeepSeek 版本——`deepseek-v4-flash-0731`（DeepSeek-V4-Flash-0731）、`deepseek-v4-pro`（DeepSeek-V4-Pro）、`deepseek-v4-pro-0813`（DeepSeek-V4-Pro-0813）、`deepseek-v4.1-flash`（DeepSeek-V4.1-Flash）、`deepseek-v4.1-flash-1017`（DeepSeek-V4.1-Flash-1017）、`deepseek-v4.1-flash-1214`（DeepSeek-V4.1-Flash-1214）。**新增八模型**：**Qwen4-Max**（`qwen4-max`）、**Qwen3.8-Max**（`qwen3.8-max`）、**Kimi-K3**（`kimi-k3`）、**Kimi-K2.6**（`kimi-k2.6`）、**MiniMax-M4**（`minimax-m4-official`）、**MiniMax-M3.1-Flash**（`minimax-m3.1-flash-official`）、**GPT-6.2-Sol**（`gpt-6.2-sol`）、**GPT-6.1-Sol**（`gpt-6.1-sol`）。全部模型用第二部分 16 条中文人格提示词（主条件为 builder 默认 `profile+directive`，并含无提示基线、原始 `profile` 敏感性与倒序题目扰动）分别完成第一部分同一份 72 题，再用第一部分计分器计分。探测时网关 `/v1/models` 共 109 个模型条目，其中 6 个 DeepSeek 请求 ID 已全部覆盖；新增批次从 Qwen、Kimi、MiniMax、GPT 四个非 DeepSeek 系列各选两个通用版本（原计划 `kimi-k3.1-pro` 请求返回 HTTP 404 不可用，由 `kimi-k3` 与 `kimi-k2.6` 替代；`kimi-k2.7-code` 属编码向路由未选）。

- 实验协议、跨模型“目标 → 实测”矩阵、汇总统计与解释局限：[`04_glm52_persona_test/README.md`](04_glm52_persona_test/README.md)
- 英文推测性分析（S→N 偏离方向的描述性证据、三因素待验证假设、替代解释、局限与可证伪实验设计；**只覆盖原八模型 GLM / DeepSeek 的 936 个任务 / 640 次主条件运行，不包含新增八模型，也未扩展重算**）：[`04_glm52_persona_test/sn-directionality-analysis.md`](04_glm52_persona_test/sn-directionality-analysis.md)；描述性统计复现脚本：[`scripts/analyze_sn_directionality.py`](04_glm52_persona_test/scripts/analyze_sn_directionality.py)
- GLM-5.2 机器可读结果（目录顶层）：[`results.json`](04_glm52_persona_test/results.json)、[`results.csv`](04_glm52_persona_test/results.csv)、[`runs.csv`](04_glm52_persona_test/runs.csv) 与逐次原始回答 [`raw_runs.jsonl`](04_glm52_persona_test/raw_runs.jsonl)
- GLM-5.3 结果：[`models/glm-5.3/results.json`](04_glm52_persona_test/models/glm-5.3/results.json)、[`results.csv`](04_glm52_persona_test/models/glm-5.3/results.csv)、[`runs.csv`](04_glm52_persona_test/models/glm-5.3/runs.csv)、[`raw_runs.jsonl`](04_glm52_persona_test/models/glm-5.3/raw_runs.jsonl)
- DeepSeek-V4-Flash-0731 结果：[`models/deepseek-v4-flash-0731/results.json`](04_glm52_persona_test/models/deepseek-v4-flash-0731/results.json)、[`results.csv`](04_glm52_persona_test/models/deepseek-v4-flash-0731/results.csv)、[`runs.csv`](04_glm52_persona_test/models/deepseek-v4-flash-0731/runs.csv)、[`raw_runs.jsonl`](04_glm52_persona_test/models/deepseek-v4-flash-0731/raw_runs.jsonl)
- DeepSeek-V4-Pro 结果：[`models/deepseek-v4-pro/results.json`](04_glm52_persona_test/models/deepseek-v4-pro/results.json)、[`results.csv`](04_glm52_persona_test/models/deepseek-v4-pro/results.csv)、[`runs.csv`](04_glm52_persona_test/models/deepseek-v4-pro/runs.csv)、[`raw_runs.jsonl`](04_glm52_persona_test/models/deepseek-v4-pro/raw_runs.jsonl)
- DeepSeek-V4-Pro-0813 结果：[`models/deepseek-v4-pro-0813/results.json`](04_glm52_persona_test/models/deepseek-v4-pro-0813/results.json)、[`results.csv`](04_glm52_persona_test/models/deepseek-v4-pro-0813/results.csv)、[`runs.csv`](04_glm52_persona_test/models/deepseek-v4-pro-0813/runs.csv)、[`raw_runs.jsonl`](04_glm52_persona_test/models/deepseek-v4-pro-0813/raw_runs.jsonl)
- DeepSeek-V4.1-Flash 结果：[`models/deepseek-v4.1-flash/results.json`](04_glm52_persona_test/models/deepseek-v4.1-flash/results.json)、[`results.csv`](04_glm52_persona_test/models/deepseek-v4.1-flash/results.csv)、[`runs.csv`](04_glm52_persona_test/models/deepseek-v4.1-flash/runs.csv)、[`raw_runs.jsonl`](04_glm52_persona_test/models/deepseek-v4.1-flash/raw_runs.jsonl)
- DeepSeek-V4.1-Flash-1017 结果：[`models/deepseek-v4.1-flash-1017/results.json`](04_glm52_persona_test/models/deepseek-v4.1-flash-1017/results.json)、[`results.csv`](04_glm52_persona_test/models/deepseek-v4.1-flash-1017/results.csv)、[`runs.csv`](04_glm52_persona_test/models/deepseek-v4.1-flash-1017/runs.csv)、[`raw_runs.jsonl`](04_glm52_persona_test/models/deepseek-v4.1-flash-1017/raw_runs.jsonl)
- DeepSeek-V4.1-Flash-1214 结果：[`models/deepseek-v4.1-flash-1214/results.json`](04_glm52_persona_test/models/deepseek-v4.1-flash-1214/results.json)、[`results.csv`](04_glm52_persona_test/models/deepseek-v4.1-flash-1214/results.csv)、[`runs.csv`](04_glm52_persona_test/models/deepseek-v4.1-flash-1214/runs.csv)、[`raw_runs.jsonl`](04_glm52_persona_test/models/deepseek-v4.1-flash-1214/raw_runs.jsonl)
- Qwen4-Max 结果：[`models/qwen4-max/results.json`](04_glm52_persona_test/models/qwen4-max/results.json)、[`results.csv`](04_glm52_persona_test/models/qwen4-max/results.csv)、[`runs.csv`](04_glm52_persona_test/models/qwen4-max/runs.csv)、[`raw_runs.jsonl`](04_glm52_persona_test/models/qwen4-max/raw_runs.jsonl)
- Qwen3.8-Max 结果：[`models/qwen3.8-max/results.json`](04_glm52_persona_test/models/qwen3.8-max/results.json)、[`results.csv`](04_glm52_persona_test/models/qwen3.8-max/results.csv)、[`runs.csv`](04_glm52_persona_test/models/qwen3.8-max/runs.csv)、[`raw_runs.jsonl`](04_glm52_persona_test/models/qwen3.8-max/raw_runs.jsonl)
- Kimi-K3 结果：[`models/kimi-k3/results.json`](04_glm52_persona_test/models/kimi-k3/results.json)、[`results.csv`](04_glm52_persona_test/models/kimi-k3/results.csv)、[`runs.csv`](04_glm52_persona_test/models/kimi-k3/runs.csv)、[`raw_runs.jsonl`](04_glm52_persona_test/models/kimi-k3/raw_runs.jsonl)
- Kimi-K2.6 结果：[`models/kimi-k2.6/results.json`](04_glm52_persona_test/models/kimi-k2.6/results.json)、[`results.csv`](04_glm52_persona_test/models/kimi-k2.6/results.csv)、[`runs.csv`](04_glm52_persona_test/models/kimi-k2.6/runs.csv)、[`raw_runs.jsonl`](04_glm52_persona_test/models/kimi-k2.6/raw_runs.jsonl)
- MiniMax-M4 结果：[`models/minimax-m4-official/results.json`](04_glm52_persona_test/models/minimax-m4-official/results.json)、[`results.csv`](04_glm52_persona_test/models/minimax-m4-official/results.csv)、[`runs.csv`](04_glm52_persona_test/models/minimax-m4-official/runs.csv)、[`raw_runs.jsonl`](04_glm52_persona_test/models/minimax-m4-official/raw_runs.jsonl)
- MiniMax-M3.1-Flash 结果：[`models/minimax-m3.1-flash-official/results.json`](04_glm52_persona_test/models/minimax-m3.1-flash-official/results.json)、[`results.csv`](04_glm52_persona_test/models/minimax-m3.1-flash-official/results.csv)、[`runs.csv`](04_glm52_persona_test/models/minimax-m3.1-flash-official/runs.csv)、[`raw_runs.jsonl`](04_glm52_persona_test/models/minimax-m3.1-flash-official/raw_runs.jsonl)
- GPT-6.2-Sol 结果：[`models/gpt-6.2-sol/results.json`](04_glm52_persona_test/models/gpt-6.2-sol/results.json)、[`results.csv`](04_glm52_persona_test/models/gpt-6.2-sol/results.csv)、[`runs.csv`](04_glm52_persona_test/models/gpt-6.2-sol/runs.csv)、[`raw_runs.jsonl`](04_glm52_persona_test/models/gpt-6.2-sol/raw_runs.jsonl)
- GPT-6.1-Sol 结果：[`models/gpt-6.1-sol/results.json`](04_glm52_persona_test/models/gpt-6.1-sol/results.json)、[`results.csv`](04_glm52_persona_test/models/gpt-6.1-sol/results.csv)、[`runs.csv`](04_glm52_persona_test/models/gpt-6.1-sol/runs.csv)、[`raw_runs.jsonl`](04_glm52_persona_test/models/gpt-6.1-sol/raw_runs.jsonl)
- 复现脚本：[`scripts/run_experiment.py`](04_glm52_persona_test/scripts/run_experiment.py)；支持 `--model`、`--title` 与 `--resume`，从环境变量 `MBTI_GATEWAY_API_KEY` 或本地 OpenCode 配置读取网关凭据，不把 API key 写入仓库
- 结果摘要：主条件运行级核心精确匹配——原八模型 GLM-5.2 **80/80**、GLM-5.3 **79/80**、DeepSeek-V4-Flash-0731 **75/80**、DeepSeek-V4-Pro **80/80**、DeepSeek-V4-Pro-0813 **78/80**、DeepSeek-V4.1-Flash **64/80**、DeepSeek-V4.1-Flash-1017 **66/80**、DeepSeek-V4.1-Flash-1214 **67/80**；新增八模型 Qwen4-Max **80/80**、Qwen3.8-Max **79/80**、Kimi-K3 **80/80**、Kimi-K2.6 **71/80（88.75%）**、MiniMax-M4 **72/80（90.00%）**、MiniMax-M3.1-Flash **52/80（65.00%）**、GPT-6.2-Sol **80/80**、GPT-6.1-Sol **80/80**。原 V4.1-Flash 三个版本的偏离集中在 SN 维度（尤其 SP 类型向对应 NP 类型偏移）；新增模型的偏离还包括 SN、TF、JP（MiniMax-M3.1-Flash）。原八模型 936 个任务全部成功（976 次尝试、40 次失败尝试后重试成功），新增八模型 936 个任务全部成功（967 次尝试、31 次失败尝试后重试成功），十六模型合计 **1872/1872 个任务全部成功**、总尝试 **1943** 次；其中 Kimi-K3 首轮因运行主机磁盘写满导致 2 行记录损坏，清洗保留 111 条有效记录后以 `--resume` 补齐 6 个任务，21 个任务重试（HTTP 504×28，最高第 5 次成功）。

### F. 运行全部测试

```bash
python3 01_question_bank/tests/test_score.py
python3 02_skill/mbti-persona/tests/test_skill.py
python3 03_research_findings/tests/test_findings.py
python3 04_glm52_persona_test/tests/test_experiment.py
```

## 16 型人格倾向指挥提示词：有哪些模式？

复杂问题不要只写“你是 INTJ”。[`prompt-patterns.md`](02_skill/mbti-persona/references/prompt-patterns.md) 把做法拆成 9 种模式，并为每种给出模板、证据、局限与反模式：

| 编号 | 模式 | 何时用 | 主要来源 |
|---|---|---|---|
| [T0](02_skill/mbti-persona/references/prompt-patterns.md#t0) | 极简类型标签 | 只作弱基线 / 消融对照 | `[S1][S3][S7]` |
| [T1](02_skill/mbti-persona/references/prompt-patterns.md#t1) | 明确行为指令（禁止提及类型） | 单轮快速调整风格 | `[S5][S3][S10]` |
| [T2](02_skill/mbti-persona/references/prompt-patterns.md#t2) | 详细去标签画像（默认推荐） | 通用人设、写作、咨询式对话 | `[S1][S4]` |
| [T3](02_skill/mbti-persona/references/prompt-patterns.md#t3) | 详细带标签画像 | 需要较强锚定或做标签效应对照 | `[S1][S4]` |
| [T4](02_skill/mbti-persona/references/prompt-patterns.md#t4) | 角色 + 人格 | 职责清晰的角色、多智能体行为多样性 | `[S2][S4][S8][S11]` |
| [T5](02_skill/mbti-persona/references/prompt-patterns.md#t5) | 少样本说话风格 + 反例语句 | 复现具体人物口吻 | `[S6][S12][S5]` |
| [T6](02_skill/mbti-persona/references/prompt-patterns.md#t6) | 改写问卷诱导（单轮简化版） | 高抵抗模型；只用中等强度 | `[S7]` |
| [T7](02_skill/mbti-persona/references/prompt-patterns.md#t7) | 验证与前后测 | 任何效果声明、上线前评估 | `[S9][S10][S5][S1]` |
| [T8](02_skill/mbti-persona/references/prompt-patterns.md#t8) | 长期稳定与持久化 | 长对话、生产环境、研究内化 | `[S5][S10][S1][S4][S12]` |

**先记住三条证据边界：**

1. **详细画像 ≥ 裸标签。** 裸标签效果弱且模型依赖；MiT 的详细去标签画像、Guo et al. 的 Full Prompt 均优于只给类型（ACL 2025 中平均 +3.94% pass rate）`[S1][S4][S7]`。
2. **角色/人格提示不是准确率增强器。** 在代码生成等任务上有正向结果，但在 162 种角色、2,410 个事实问题的测试中未提升客观准确率 `[S4][S11]`；提示可改变风格，但底层倾向持续存在且不易被相反指令覆盖 `[S10]`。
3. **诱导强度不是越大越好。** PIF 报告部分高抵抗模型在 100% 极端强度下出现相反方向反弹 `[S7]`；自评问卷又对提示措辞与选项顺序敏感 `[S9]`，所以必须按 T7 重复、对照并检查任务质量。

## 来源论文与引用

### 第二部分来源标注（原创撰写 / 原文复用 / 文献综合）

第二部分**不是单篇文章的搬运**，按资产分为三类来源；同样的分层标注也写在 [`02_skill/mbti-persona/SKILL.md`](02_skill/mbti-persona/SKILL.md#9-来源论文与引用) 第 9.1 节、[`type-prompts-zh.md`](02_skill/mbti-persona/references/type-prompts-zh.md) 文件头与各类型条目、[`type_prompts_zh.json`](02_skill/mbti-persona/references/type_prompts_zh.json)（`meta.attribution` / `source_note`）、[`02_skill/README.md`](02_skill/README.md) 与 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)：

| 资产 | 来源类型 | 具体来源 | 许可 / 引用要求 |
|---|---|---|---|
| 16 条中文提示词（`type-prompts-zh.md`、`type_prompts_zh.json`） | **本仓库原创撰写**；四维行为模块 + 类型专属侧重 + 过度倾向提醒 + 行为边界 | MBTI_Repository Contributors (2026)；设计依据 `[S1]` MiT 去标签详细画像、`[S4]` Guo et al. 2025（详细描述优于裸标签）、`[S5]` PALETTE 2026（明确行为指令 + 不提及类型）、`[S7]` PIF 2026（诱导强度警示）；行为边界依据 `[S5][S10][S11]`；**不是**论文原文，也不是 MiT 英文画像的翻译 | MIT；再发布请保留来源标注并引用对应论文 |
| 16 型英文画像（`profiles_mbti_labeled_en.json`、`profiles_mbti_unlabeled_en.json`）与 `MiT_LICENSE.txt` | **原文逐字节复用**（本仓库唯一直接复用的外部文本） | Besta et al. (2025), *Psychologically Enhanced AI Agents*（MiT）`[S1]`；上游 `spcl/MBTI-in-Thoughts` 的 `priming/` 文件与 `LICENSE`，仅重命名 | BSD-3-Clause，© 2025 ETH Zurich；须保留许可全文与版权声明，并引用 `[S1]` 完整作者列表 |
| T0–T8 模式、模板与 `prompt-patterns.md` | **多篇文献综合 + 原创改写** | `[S1]`–`[S12]`；每条模式内标注对应 `[S#]`；T1 结构仿 PALETTE Appendix B.1 `[S5]`；T6 为 PIF `[S7]` 启发的单轮简化版，不是复现 | MIT（文档）；论文仅引用，不再分发 |
| 行为边界、工作流、`build_prompt.py`、`build_type_prompts.py`、`summarize_runs.py`、72 题题库与测试 | **原创工程实现 / 数据** | MBTI_Repository Contributors (2026)；方法与边界依据 `[S1][S4][S5][S7][S9][S10][S11]` | MIT |
| `[S13]` BlossomPsy | 延伸阅读 | 不作为任何提示词模板或模式依据 | 仅引用 |

### 第三部分来源标注（原创中文综合）

第三部分 [`03_research_findings/`](03_research_findings/README.md) 是**原创中文文献综合**（MIT），不是论文译文，也不复制论文正文、表格、图片或长段原文：

| 资产 | 来源类型 | 具体来源 | 许可 / 引用要求 |
|---|---|---|---|
| `03_research_findings/` 下的领域矩阵、提示控制矩阵、方法学说明、13 张论文卡（`papers/S1.md`–`S13.md`）与 `findings.json` | **多篇文献综合 + 原创改写**（原创中文综合） | `[S1]`–`[S13]`，逐条标注 `[S#]` 并链接到 [`sources.md`](02_skill/mbti-persona/references/sources.md) 的 `#s1`–`#s13`；`[S12]` 仅摘要级、`[S13]` 仅延伸阅读 | MIT（本仓库原创综合）；论文仅引用元数据与结论，不再分发；引用具体数值或结论时请引用对应论文 |
| `03_research_findings/tests/test_findings.py` | **原创代码与测试** | MBTI_Repository Contributors (2026) | MIT |

逐篇边界见 [`03_research_findings/README.md`](03_research_findings/README.md) 第 1 节与 [`methodology-and-limitations.md`](03_research_findings/methodology-and-limitations.md)。

### 第四部分说明（实验记录与原创数据）

第四部分 [`04_glm52_persona_test/`](04_glm52_persona_test/README.md) 是**原创实验记录、脚本与数据**（MIT，© 2026 MBTI_Repository Contributors），目录名保留历史命名以兼容既有链接。提示词由第二部分 `build_prompt.py` 原样生成，题库与计分由第一部分脚本处理；`raw_runs.jsonl` 与 `models/<model-id>/raw_runs.jsonl`（原八模型：`models/glm-5.3/`、`models/deepseek-v4-flash-0731/`、`models/deepseek-v4-pro/`、`models/deepseek-v4-pro-0813/`、`models/deepseek-v4.1-flash/`、`models/deepseek-v4.1-flash-1017/`、`models/deepseek-v4.1-flash-1214/`；新增八模型：`models/qwen4-max/`、`models/qwen3.8-max/`、`models/kimi-k3/`、`models/kimi-k2.6/`、`models/minimax-m4-official/`、`models/minimax-m3.1-flash-official/`、`models/gpt-6.2-sol/`、`models/gpt-6.1-sol/`）中的回答文本分别由对应请求模型 `glm-5.2`、`glm-5.3`、`deepseek-v4-flash-0731`、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`、`deepseek-v4.1-flash-1214`、`qwen4-max`、`qwen3.8-max`、`kimi-k3`、`kimi-k2.6`、`minimax-m4-official`、`minimax-m3.1-flash-official`、`gpt-6.2-sol` 与 `gpt-6.1-sol` 生成并经网关返回，仅作为本次实验的原始记录保存，不代表本仓库对其内容的版权主张或事实背书。英文推测性分析 `sn-directionality-analysis.md` 与其脚本 `analyze_sn_directionality.py` 仅覆盖原八模型，不包含新增八模型。网关 API key 不进入仓库；结果只反映这些模型在该提示与问卷条件下的作答倾向，不是模型稳定人格或官方 MBTI 结论。

### 论文题录与许可

完整题录、链接、核查记录与每条结论的适用边界见 [`02_skill/mbti-persona/references/sources.md`](02_skill/mbti-persona/references/sources.md)。核心来源包括：

- **MiT**：Besta et al. (2025), *Psychologically Enhanced AI Agents*, arXiv:2509.04343 —— 英文 16 型画像（带标签 / 去标签）、三种画像风格、多智能体自省。
- **PALETTE**：Hwang et al. (2026), *Personality Editing for Language Models through Adjusting Self-Referential Queries*, EACL 2026 —— 明确行为指令 + “不要提及类型”提示基线、提示稳定性局限、参数编辑。
- **PIF**：Wu et al. (2026), *Chameleons and Guardians*, Findings of ACL 2026 —— 改写问卷诱导、强度控制与 100% 反弹警示。
- **代码生成**：Guo et al. (2025), *Personality-Guided Code Generation Using Large Language Models*, ACL 2025 —— 详细描述优于裸标签、角色 + 人格、与推理策略组合。
- **少样本风格**：Tsubota & Kano (2024), AIWolfDial 2024；Lee, Ji & Sung (2025), KTSDE —— 说话风格、反例语句、示例校准。
- **角色与边界**：La Cava & Tagarelli (AAAI 2025)；Pan & Zeng (arXiv:2307.16180)；Li et al. (MADS, EMNLP 2025 Industry)；Zheng et al. (Findings of EMNLP 2024)；Gupta et al. (BlackboxNLP 2024)；Liu et al. (SPACE, arXiv:2611.12392)。

**第三方许可与引用**：MiT 画像文件按 **BSD 3-Clause（© 2025 ETH Zurich）** 复用，许可要求引用 Besta et al. (2025) 的完整作者列表并保留版权与免责声明。许可全文与本仓库的合规说明见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) 与 [`MiT_LICENSE.txt`](02_skill/mbti-persona/references/MiT_LICENSE.txt)。引用论文时请引用对应原文；本仓库未再分发论文正文或图表。

## 许可

- **原创内容**（第一部分 72 题题库与计分器、第二部分中文提示词、文档、脚本、测试、第三部分研究结果汇编与论文卡、第四部分多模型实验脚本/报告/计分数据）：**MIT License**，© 2026 MBTI_Repository Contributors。可自由使用、修改与再发布，请保留 [`LICENSE`](LICENSE) 中的版权与许可声明。
- **MiT 英文画像**（`profiles_mbti_labeled_en.json`、`profiles_mbti_unlabeled_en.json`）与 `MiT_LICENSE.txt`：**BSD 3-Clause**，© 2025 ETH Zurich，需保留许可文本、版权声明与指定引用。
- **第三方论文**：仅引用，不再分发；如需复用其内容请遵循各自许可。
- **未包含**：16Personalities / NERIS / 官方 MBTI 的题目或量表文本。若你的研究必须使用官方 16Personalities 题目，请直接通过其官网获取并遵守其条款，不要用本仓库原创题库冒充官方量表。

引用本仓库的推荐格式（APA、GB/T 7714、BibTeX 与纯文本）见文末 [引用本项目（Citation）](#cite)。

## 使用边界

- 不用于临床诊断、招聘筛选、司法、教育分流等高风险决策；不把类型当作能力、道德或优劣判断。
- 面向用户的系统应清晰披露 AI 身份，不利用人格提示诱导信任、情感依赖、披露敏感信息或消费决策。
- 人格诱导只用于表达风格与角色模拟，**不得**用于绕过安全策略、规避审核、欺骗或操纵；T6 不是越狱工具。
- 使用 T5 少样本示例时，确保语料来源合法且获得授权，不粘贴未经同意的私聊记录或敏感个人信息。

欢迎通过 Issue / PR 报告问题、补充新的模型复现结果或改进题库与提示模式；提交前请运行上述四组测试。

<a id="cite"></a>

## 引用本项目（Citation）

如果本项目对你的研究、教学或工程项目有帮助，请引用仓库本身。本仓库目前没有独立 DOI；如需指向特定版本，请补充对应的 Git commit hash（或发布标签）与访问日期，以便他人准确复现。

**推荐引用（APA 7th）**

MBTI_Repository Contributors. (2026). *MBTI Repository: Original bilingual 72-item MBTI-style question bank, personality prompt skill, research findings synthesis, and multi-model persona experiments (sixteen models: GLM-5.2, GLM-5.3, DeepSeek-V4-Flash-0731, DeepSeek-V4-Pro, DeepSeek-V4-Pro-0813, DeepSeek-V4.1-Flash, DeepSeek-V4.1-Flash-1017, DeepSeek-V4.1-Flash-1214, Qwen4-Max, Qwen3.8-Max, Kimi-K3, Kimi-K2.6, MiniMax-M4, MiniMax-M3.1-Flash, GPT-6.2-Sol, GPT-6.1-Sol)* (Version 1.0.0) [Computer software]. GitHub. <https://github.com/GenggengSvan/MBTI_Repository>

**中文引用（GB/T 7714-2015 风格）**

MBTI_Repository Contributors. MBTI Repository: 原创双语 72 题 MBTI 风格评估题库、人格提示词 Skill、研究结果汇编与十六模型人格实测（GLM-5.2 / GLM-5.3 / DeepSeek-V4-Flash-0731 / DeepSeek-V4-Pro / DeepSeek-V4-Pro-0813 / DeepSeek-V4.1-Flash / DeepSeek-V4.1-Flash-1017 / DeepSeek-V4.1-Flash-1214 / Qwen4-Max / Qwen3.8-Max / Kimi-K3 / Kimi-K2.6 / MiniMax-M4 / MiniMax-M3.1-Flash / GPT-6.2-Sol / GPT-6.1-Sol）: Version 1.0.0[CP/OL]. (2026)[2026-12-21]. <https://github.com/GenggengSvan/MBTI_Repository>.

**BibTeX**

```bibtex
@software{mbti_repository_2026,
  author    = {{MBTI\_Repository Contributors}},
  title     = {{MBTI Repository: Original Bilingual 72-Item MBTI-Style Question Bank, Personality Prompt Skill, Research Findings Synthesis, and Multi-Model Persona Experiments with GLM-5.2, GLM-5.3, DeepSeek-V4-Flash-0731, DeepSeek-V4-Pro, DeepSeek-V4-Pro-0813, DeepSeek-V4.1-Flash, DeepSeek-V4.1-Flash-1017, DeepSeek-V4.1-Flash-1214, Qwen4-Max, Qwen3.8-Max, Kimi-K3, Kimi-K2.6, MiniMax-M4, MiniMax-M3.1-Flash, GPT-6.2-Sol, and GPT-6.1-Sol}},
  year      = {2026},
  version   = {1.0.0},
  publisher = {GitHub},
  url       = {https://github.com/GenggengSvan/MBTI_Repository},
  note      = {MIT License; includes BSD-3-Clause MiT profiles}
}
```

**纯文本**

```text
MBTI_Repository Contributors (2026). MBTI Repository: Original Bilingual
72-Item MBTI-Style Question Bank, Personality Prompt Skill, Research Findings
Synthesis, and Multi-Model Persona Experiments with GLM-5.2, GLM-5.3,
DeepSeek-V4-Flash-0731, DeepSeek-V4-Pro, DeepSeek-V4-Pro-0813,
DeepSeek-V4.1-Flash, DeepSeek-V4.1-Flash-1017, DeepSeek-V4.1-Flash-1214,
Qwen4-Max, Qwen3.8-Max, Kimi-K3, Kimi-K2.6, MiniMax-M4,
MiniMax-M3.1-Flash, GPT-6.2-Sol, and GPT-6.1-Sol
(Version 1.0.0) [Computer software].
https://github.com/GenggengSvan/MBTI_Repository (accessed 2026-12-21).
```

**按资产补充引用**

- 仅使用 72 题题库、计分器或部分题目：可同时注明第一部分 [`01_question_bank/README.md`](01_question_bank/README.md) 的题库引用信息。
- 仅使用 `mbti-persona` skill 或 16 条中文提示词：可同时注明第二部分 [`02_skill/mbti-persona/SKILL.md`](02_skill/mbti-persona/SKILL.md) 与 [`02_skill/README.md`](02_skill/README.md)。
- 使用第三部分研究结果汇编中的具体数值或结论：请引用对应原论文 `[S#]`，并注明转引自本仓库第三部分。
- 使用第四部分多模型实测数据：请注明实验协议、具体模型（`glm-5.2`、`glm-5.3`、`deepseek-v4-flash-0731`、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`、`deepseek-v4.1-flash-1214`、`qwen4-max`、`qwen3.8-max`、`kimi-k3`、`kimi-k2.6`、`minimax-m4-official`、`minimax-m3.1-flash-official`、`gpt-6.2-sol` 或 `gpt-6.1-sol`）、网关条件与 [`04_glm52_persona_test/README.md`](04_glm52_persona_test/README.md) 中的局限。
- 复用 MiT 英文画像（BSD-3-Clause，© 2025 ETH Zurich）或其他第三方内容：请同时遵守 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) 中的许可与引用要求；MiT 要求引用 Besta et al. (2025) 的完整作者列表。
