# 第二部分：16 型人格倾向提示词 skill（`mbti-persona`）

> **水印 / Watermark**：本文件属于 `mbti-persona` skill，来源于 **GenggengSvan** 的 **MBTI_Repository**：<https://github.com/GenggengSvan/MBTI_Repository>。使用、复制、修改或再发布时请保留本水印、来源标注与仓库链接。

本目录提供一个可直接安装、可复用、可验证的 agent skill：**`mbti-persona`**。它把“16 型人格 / MBTI 风格”的提示词经验整理为 9 种证据化模式（T0–T8），内置 16 条中文去标签 system prompt 与 MiT 的 16 型英文画像，并用第一部分原创题库搭建了前后测闭环。每条模式与模板都在 [`mbti-persona/references/sources.md`](mbti-persona/references/sources.md) 中标注来源论文 `[S1]`–`[S13]`。

> 设计目标不是“让模型变成某种人格”，而是帮助你在**明确边界、保留来源、能够验证**的前提下，稳定地引导模型的措辞、关注点、论证方式与表达风格。

> **第三部分（研究结果汇编）**：`[S1]`–`[S13]` 的逐领域证据矩阵、提示控制与模型差异、方法学限制与 13 张论文卡见 [`../03_research_findings/README.md`](../03_research_findings/README.md)。该目录是独立于本 skill 的原创中文文献综合，不改变这里的提示词与模式，只提供可核查的引用依据与边界。

## 1. 目录结构

```text
02_skill/
├── README.md                              # 本文件：安装、快速使用、许可
└── mbti-persona/                          # skill 本体（安装时复制/链接整个目录）
    ├── SKILL.md                           # skill 入口：工作流、模式表、16 型索引、安全边界、引用
    ├── references/
    │   ├── prompt-patterns.md             # T0–T8 模式、模板、证据、局限、决策树、反模式
    │   ├── sources.md                     # [S1]–[S13] 来源元数据、链接、核查与使用边界
    │   ├── type-prompts-zh.md             # 16 条中文去标签提示词（带 #istj … 锚点）
    │   ├── type_prompts_zh.json           # 同上结构化版本
    │   ├── profiles_mbti_labeled_en.json  # MiT 英文带标签画像（BSD-3-Clause，原样复用）
    │   ├── profiles_mbti_unlabeled_en.json# MiT 英文去标签画像（BSD-3-Clause，原样复用）
    │   └── MiT_LICENSE.txt                # MiT 仓库 BSD-3-Clause 许可原文
    ├── scripts/
    │   ├── build_prompt.py                # 提示词生成 CLI（6 种 pattern × 16 型 × 中/英文）
    │   ├── build_type_prompts.py          # 生成 references/type-prompts-zh.md 与 .json
    │   └── summarize_runs.py              # 前后测多轮汇总（类型分布、均值/范围/标准差、基线偏移、目标匹配）
    └── tests/
        └── test_skill.py                  # 提示词、生成器、builder、文档锚点与相对链接测试
```

## 2. 安装为 skill

`mbti-persona/` 是一个自包含的 skill 目录：入口为 `SKILL.md`（YAML frontmatter 含 `name` 与触发用 `description`），脚本、参考文件、测试都在同一目录内。**安装时复制整个 `mbti-persona/` 目录，而不是只复制 `SKILL.md`。**

### 2.1 OpenCode

OpenCode 会自动发现以下位置（目录名即 skill ID，需为 `mbti-persona`）：

| 范围 | 路径 |
|---|---|
| 全局 | `~/.config/opencode/skills/mbti-persona/` |
| 项目 | `<项目根>/.opencode/skills/mbti-persona/` |
| 兼容路径（OpenCode 也会读取） | `~/.claude/skills/`、`~/.agents/skills/` 及项目级的 `.claude/skills/`、`.agents/skills/` |

```bash
# 在仓库根目录执行：全局安装
mkdir -p ~/.config/opencode/skills
cp -R 02_skill/mbti-persona ~/.config/opencode/skills/mbti-persona

# 或：项目级安装
mkdir -p .opencode/skills
cp -R 02_skill/mbti-persona .opencode/skills/mbti-persona
```

安装后，在对话中直接描述需求（例如“用 mbti-persona skill 给 INTJ 写一个中文角色 system prompt，并给我验证方案”）即可触发；在 OpenCode 中也可以用 `@mbti-persona` 显式加载。OpenCode 根据**目录名**确定 skill ID；如果改了目录名，请同步调整加载方式。

### 2.2 其他支持 Agent Skills 的客户端

Claude Code 等客户端通常读取 `~/.claude/skills/mbti-persona/` 或项目的 `.claude/skills/mbti-persona/`；本 skill 使用通用 `SKILL.md` + YAML frontmatter 结构，可直接复制过去。若客户端有额外 frontmatter 要求，以其文档为准。

### 2.3 独立安装后的注意事项

`summarize_runs.py` 处理**原始作答**时需要第一部分计分脚本 `01_question_bank/scoring/score.py`。在仓库内运行时它会自动定位；若把 `mbti-persona/` 单独复制到 `~/.config/opencode/skills/`，有两种办法：

1. 处理**预得分 JSON**（先运行 `score.py --format json`），`summarize_runs.py` 不需要计分脚本；
2. 处理原始作答时加参数：`--score-script /path/to/MBTI_Repository/01_question_bank/scoring/score.py`（题库默认取该脚本旁的 `data/questions.csv`，也可用 `--bank` 指定）。

提示词生成脚本 `build_prompt.py`、`build_type_prompts.py` 不依赖第一部分，独立安装后可直接运行。

## 3. 快速使用

以下命令默认在 `02_skill/mbti-persona/`（skill 根目录）运行，均只需 Python 3.9+ 标准库。

### 3.1 直接复制现成提示词

- 中文 16 型完整提示词：[`mbti-persona/references/type-prompts-zh.md`](mbti-persona/references/type-prompts-zh.md)（每个类型一个 `text` 代码块，约 650–700 字符；文件头与每个类型条目均附**来源标注**）
- 结构化数据：[`mbti-persona/references/type_prompts_zh.json`](mbti-persona/references/type_prompts_zh.json)（`meta.attribution` 与 `types.<CODE>.source_note` 记录来源）
- 英文画像：[`mbti-persona/references/profiles_mbti_unlabeled_en.json`](mbti-persona/references/profiles_mbti_unlabeled_en.json)（去标签）/ [`profiles_mbti_labeled_en.json`](mbti-persona/references/profiles_mbti_labeled_en.json)（带标签）——MiT `[S1]` 原文逐字节复用（BSD-3-Clause）

### 3.2 用 builder 组装提示词

```bash
# 默认推荐：中文去标签详细画像 + 明确行为指令（T2 + T1）
python3 scripts/build_prompt.py --type INTJ --pattern profile+directive --lang zh --out prompt.txt

# 英文带标签 MiT 画像（T3）
python3 scripts/build_prompt.py --type ENFP --pattern profile --lang en --label --out prompt_en.txt

# 角色 + 人格（T4）
python3 scripts/build_prompt.py --type ISTJ --pattern profile+directive --lang zh \
  --role "代码审查员" --task "审查并发缓存模块的 PR" --out reviewer.txt

# 少样本口吻（T5）：需要自行准备风格说明、示例与反例文件
python3 scripts/build_prompt.py --type INTP --pattern fewshot --lang zh \
  --style-notes "句子偏短，常用“可能/看情况”" \
  --examples-file examples.txt --uncharacteristic-file never_say.txt --out prompt.txt

# 改写问卷诱导（T6，单轮简化版）：induction.txt 每行一条第一人称陈述
python3 scripts/build_prompt.py --type ENTP --pattern induction --lang zh \
  --induction-file induction.txt --out prompt.txt

# 列出类型代码 / 查看全部参数
python3 scripts/build_prompt.py --list-types
python3 scripts/build_prompt.py --help
```

完整模式选择表、参数说明、验证流程与故障排查见 [`mbti-persona/SKILL.md`](mbti-persona/SKILL.md)。

### 3.3 用第一部分题库做前后测

```bash
# 假设原始作答放在 runs/ 下，命名 answers_<condition>_<run>.json|csv
python3 scripts/summarize_runs.py --dir runs/ --baseline baseline --target INFJ-A

# 汇总预得分 JSON（无需计分脚本）
python3 scripts/summarize_runs.py \
  --run baseline=base_scores.json --run primed=primed_scores.json --format json
```

输出包括：各条件类型分布、五个维度的正向百分数均值/最小/最大/范围/样本标准差、倾向计数、相对基线偏移、目标维度匹配率与 4 字母/完整类型精确匹配率。它只是**一致性检查**：自评问卷对提示措辞和选项顺序敏感（Gupta et al., 2024 `[S9]`），不能单凭一次分数断言模型具有稳定人格。完整验证流程见 [`mbti-persona/references/prompt-patterns.md#t7`](mbti-persona/references/prompt-patterns.md#t7)。

仓库第四部分 [`../04_glm52_persona_test/README.md`](../04_glm52_persona_test/README.md) 是十六模型实测记录：同一套 16 条中文人格提示词分别驱动原八模型 `glm-5.2`、`glm-5.3`、`deepseek-v4-flash-0731`、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`、`deepseek-v4.1-flash-1214`（展示为 GLM-5.2、GLM-5.3 与六个 DeepSeek 版本），以及新增八模型 `qwen4-max`、`qwen3.8-max`、`kimi-k3`、`kimi-k2.6`、`minimax-m4-official`、`minimax-m3.1-flash-official`、`gpt-6.2-sol`、`gpt-6.1-sol`（展示为 Qwen4-Max、Qwen3.8-Max、Kimi-K3、Kimi-K2.6、MiniMax-M4、MiniMax-M3.1-Flash、GPT-6.2-Sol、GPT-6.1-Sol），每个模型完成第一部分 72 题及其基线/敏感性对照，共 117 个任务；原八模型 936 个任务、新增八模型 936 个任务，十六模型共 **1872 个任务全部成功**（总尝试 1943 次）。报告附无提示基线、原始 `profile` 敏感性、倒序题目扰动、逐次原始回答、网关响应模型名与重试/耗时统计及完整局限说明，可作为按 T7 复现与报告格式的示例；其中英文推测性分析 `sn-directionality-analysis.md` 只覆盖原八模型，不含新增八模型。

### 3.4 运行测试

```bash
# 在 02_skill/mbti-persona/ 下
python3 tests/test_skill.py
python3 ../../01_question_bank/tests/test_score.py
python3 ../../03_research_findings/tests/test_findings.py
```

## 4. 来源标注与内容依据

先区分三种来源类型：**原文逐字节复用**（只有 MiT 英文画像与许可文件）、**本仓库原创撰写**（16 条中文提示词、行为边界、脚本与测试）、**多篇文献综合 + 原创改写**（T0–T8 模式、模板与文档）。逐项标注如下：

| 资产 / 模块 | 来源类型 | 具体来源 | 许可 / 引用要求 |
|---|---|---|---|
| 中文 16 型提示词（`type-prompts-zh.md`、`type_prompts_zh.json`） | **本仓库原创撰写**；四维行为模块 + 类型专属侧重 + 过度倾向提醒 + 行为边界；正文不出现四字母代码或 “MBTI” | MBTI_Repository Contributors (2026)；设计依据 `[S1]` 去标签详细画像、`[S4]` 详细描述优于裸标签、`[S5]` 明确行为指令 + 不提及类型、`[S7]` 诱导强度警示；**不是**论文原文，也不是 MiT 英文画像的翻译 | MIT；使用/再发布时保留来源标注并引用对应论文 |
| 英文 16 型画像（`profiles_mbti_labeled_en.json`、`profiles_mbti_unlabeled_en.json`） | **原文逐字节复用** | Besta et al. (2025), MiT `[S1]`，`spcl/MBTI-in-Thoughts` 的 `priming/` 文件，仅重命名 | BSD-3-Clause，© 2025 ETH Zurich；须保留许可全文与指定引用（见 [`../THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md)） |
| `MiT_LICENSE.txt` | **原文逐字节复用** | `spcl/MBTI-in-Thoughts` 的 `LICENSE` | 同上 |
| T0–T8 模式、模板与 `prompt-patterns.md` | **多篇文献综合 + 原创改写** | `[S1]`–`[S12]`，每条模式内标注对应 `[S#]`；T1 结构仿 PALETTE Appendix B.1 `[S5]`；T6 为 PIF `[S7]` 启发的单轮简化版（非复现） | MIT（文档）；论文仅引用，不再分发 |
| 行为边界与工作流 | **原创工程规范** | 本仓库撰写；结合 `[S5][S10][S11]` 的结论 | MIT |
| 前后测工具（`summarize_runs.py`）与 72 题题库 | **原创代码与数据** | 本仓库原创；方法依据 `[S9][S10][S5][S1]` | MIT |
| `[S13]` BlossomPsy | 延伸阅读 | 不作为任何提示词模板或模式依据 | 仅引用 |

第三部分 [`../03_research_findings/`](../03_research_findings/README.md) 的研究结果汇编、13 张论文卡与 `findings.json` 为**原创中文综合**（MIT），逐条标注 `[S1]`–`[S13]`，并区分 `[S12]` 摘要级与 `[S13]` 延伸阅读；其来源分层与许可说明见 [`../03_research_findings/README.md#6-来源原创性与许可`](../03_research_findings/README.md#6-来源原创性与许可)。

> 逐项来源同时写入 `type_prompts_zh.json` 的 `meta.attribution` 与 `types.<CODE>.source_note`；`type-prompts-zh.md` 文件头与每个类型条目、[`SKILL.md`](mbti-persona/SKILL.md) 第 9.1 节、根 [`README.md`](../README.md) 与 [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md) 均有相同标注。

关键结论与边界（都已在 [`sources.md`](mbti-persona/references/sources.md) 中逐条注明出处）：

- 裸标签效果弱且模型依赖；**详细画像**通常更稳（`[S1][S3][S4][S7]`）。
- **角色 + 人格**在部分模型/任务（如代码生成、用户模拟）上有正向证据，但在事实问答上不提升客观准确率（`[S2][S4][S8][S11]`）。
- **少样本风格**能帮助复现具体人物口吻，但依赖高质量示例与反例（`[S6][S12]`）。
- **PIF 的问卷改写诱导**需要控制强度：对部分模型，100% 极端强度会触发反向反弹；本 skill 的 `induction` 只是单轮简化版，不是复现（`[S7]`）。
- **提示词不是人格开关**：可改变生成风格，但内部倾向持续存在；自评问卷存在提示与选项顺序敏感性（`[S9][S10]`）。

## 5. 许可、引用与致谢

- **原创内容**（中文提示词、文档、脚本、测试、`type_prompts_zh.json`、第三部分研究结果汇编与论文卡、第四部分多模型实测报告/脚本/数据）：MIT，© 2026 MBTI_Repository Contributors，见 [`../LICENSE`](../LICENSE)。
- **MiT 英文画像与许可文件**（`profiles_mbti_labeled_en.json`、`profiles_mbti_unlabeled_en.json`、`MiT_LICENSE.txt`）：源自 `spcl/MBTI-in-Thoughts`，BSD 3-Clause，© 2025 ETH Zurich。按许可要求必须保留版权与免责声明，并在使用/再分发时引用 Besta et al. (2025) 的完整作者列表；完整声明见 [`../THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md)。
- **引用论文**：本目录只引用元数据与结论，未复制论文正文、表格或图片；引用具体模式时请引用对应论文（见 [`sources.md`](mbti-persona/references/sources.md)）。

使用本 skill 时的建议引用：

```text
MBTI_Repository Contributors (2026). mbti-persona: Evidence-informed 16-type
personality prompting skill (Version 1.0.0) [Agent skill].
https://github.com/GenggengSvan/MBTI_Repository
```

如使用仓库第四部分的十六模型实测数据，请同时注明具体请求模型、实验协议与局限，并参考根 [`README.md`](../README.md) 的引用格式。

如使用了英文 MiT 画像，请同时附上 MiT 要求的引用：

```text
Maciej Besta, Shriram Chandran, Robert Gerstenberger, Mathis Lindner,
Marcin Chrapek, Sebastian Hermann Martschat, Taraneh Ghandi, Patrick
Iff, Hubert Niewiadomski, Piotr Nyczyk, Jürgen Müller, Torsten Hoefler
(2025): Psychologically Enhanced AI Agents. In: arXiv preprint
arXiv:2509.04343
```

## 6. 重要提醒

- 本 skill 不是官方 MBTI 产品，也不属于 The Myers-Briggs Company、Myers & Briggs Foundation、NERIS 或 16Personalities；与这些机构无关联、未获其背书。
- 不要将人格提示词用于临床诊断、招聘筛选、欺骗伪装、绕过安全策略或情感操纵；面向用户的系统应披露 AI 身份。
- 任何“人格更稳定/更像某型/任务表现提升”的声明都应在你的模型、任务和语言上按 T7 复现并报告；论文结论不能直接外推。

---

> **水印 / Watermark**：本文件属于 `mbti-persona` skill，来源于 **GenggengSvan** 的 **MBTI_Repository**：<https://github.com/GenggengSvan/MBTI_Repository>。使用、复制、修改或再发布时请保留本水印、来源标注与仓库链接。
