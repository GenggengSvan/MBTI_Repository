---
name: mbti-persona
description: 当用户需要设计、生成或评估 16 型人格 / MBTI 风格的角色提示词、system prompt、角色扮演口吻、用户模拟画像或“人格倾向指挥提示词”时使用。提供 T0–T8 证据化模式、16 型去标签中文提示词、MiT 英文画像、可复现的前后测流程与来源论文引用。（触发词：16 型人格、16Personalities、MBTI、persona、角色设定、system prompt、人格提示词实验、前后测）
license: MIT (original content); bundled MiT profiles are BSD-3-Clause
---

# mbti-persona：16 型人格倾向提示词 skill

> **水印 / Watermark**：本文件属于 `mbti-persona` skill，来源于 **GenggengSvan** 的 **MBTI_Repository**：<https://github.com/GenggengSvan/MBTI_Repository>。使用、复制、修改或再发布时请保留本水印、来源标注与仓库链接。

把“16 型人格 / MBTI 风格”转成**可复用、可验证、带来源**的提示词工程资产。本 skill 做三件事：

1. **选模式**：按 T0–T8 的 9 种证据化模式，决定当前场景该用裸标签、详细画像、明确行为指令、角色叠加、少样本风格、改写问卷诱导，还是先做验证与持久化。
2. **生成提示词**：直接提供 16 个中文去标签 system prompt、MiT 的 16 型英文去标签 / 带标签画像，并用 [`scripts/build_prompt.py`](scripts/build_prompt.py) 组装成最终提示词。
3. **验证与引用**：用仓库第一部分的原创 72 题题库做前后测，[`scripts/summarize_runs.py`](scripts/summarize_runs.py) 汇总多轮结果；每条策略都能追溯到 [`references/sources.md`](references/sources.md) 中的论文 `[S1]`–`[S13]`。

> 一句话立场：**提示词可以引导措辞、关注点、论证方式与表达风格，但不是“人格开关”，也不保证提升客观任务准确率。** 详细证据与反例见 [`references/prompt-patterns.md`](references/prompt-patterns.md)。

---

## 1. 何时使用 / 何时不要使用

**适合**

- 为聊天助手、写作助手、评审、头脑风暴、多智能体角色设定稳定的表达风格与人设；
- 复现或比较 MiT / PALETTE / AIWolfDial / PIF 等论文中的提示方式；
- 为代码生成、审稿、面试官、模拟用户等“角色 + 人格”场景写提示词；
- 设计“提示是否真的改变了风格/答题倾向”的前后测与对照实验。

**不适合，或必须先说明边界**

- 临床诊断、招聘筛选、教育分流等高风险决策；
- 把四字母类型当作能力高低、道德优劣或对真实他人的定论；
- 在面向用户的系统中伪装成真人、诱导情感依赖或披露敏感信息；
- 绕过安全策略、规避内容审核、欺骗或隐蔽操纵；任何“人格诱导”都不是越狱工具。

遇到这些情况：先说明限制，只保留教育、创作、研究或风格模拟用途，并遵守平台与法律要求。

---

## 2. 核心原则（先读再做）

| 原则 | 含义 | 主要来源 |
|---|---|---|
| 详细画像优先 | 只给短标签效果弱且模型依赖；详细行为描述通常更稳 | `[S1][S4][S7]` |
| 不主动泄漏标签 | 回答中不要出现“作为一个 INTJ……”或四字母代码，风格应体现在内容组织里 | `[S5]` |
| 模式与强度按需 | 单轮用 T1/T2；要更强执行约束用 `profile+directive`；少样本用于具体口吻；诱导只用中等强度 | `[S4][S5][S6][S7]` |
| 效果高度模型依赖 | 同一提示在不同模型、语言、温度、题序下可能不同；Guardian 类模型抵抗更强，100% 强度可能反弹 | `[S2][S3][S7][S9]` |
| 不承诺准确率 | 角色/人格提示在事实问答上不必然提升准确率；提示主要改变风格，底层倾向不易被覆盖 | `[S10][S11]` |
| 边界置底优先 | 事实准确性、安全要求、用户明确指令 > 人格风格；生成的提示词始终保留行为边界 | 本 skill 工程规范；`[S5][S11]` |
| 用测量说话 | 自评问卷对措辞与选项顺序敏感；至少重复 `k ≥ 5`、设基线/对照、打乱顺序并评估任务质量 | `[S9][S10]`；见 T7 |

---

## 3. 工作流（按顺序执行）

### 第一步：明确场景，不要急着选类型

先问清或确认：

- **目标**：只要口吻像？还是要改变决策/写作风格？还是研究提示诱导效果？
- **语言**：中文（`--lang zh`）还是英文（`--lang en`）？多语言场景建议分别生成并分别验证。
- **模型**：闭源 API 还是开源权重？能否设种子？后文 T7 需要固定模型版本。
- **输出约束**：长度、格式、是否要 JSON/Markdown、是否禁止自报类型（默认禁止主动提及）。
- **成功标准**：风格可辨识、人设不崩、任务准确率不降、安全规则仍生效——分别设指标，不要只看“测出来是 INTJ”。

若用户**尚未确定类型**：可先用第一部分 72 题题库为真人或模型做一次自评（见第 6 节），再选最接近的倾向；若只是想要某类风格，直接让用户指定类型或描述目标特征即可，不必假装题库结果是心理诊断。

### 第二步：选模式

默认推荐 **`profile`（T2 去标签详细画像，中文默认 / 英文默认）**；需要更强执行约束时用 **`profile+directive`（T2/T3 + T1）**。

| 用户目标 | 推荐模式 | 对应 `--pattern` / 参数 | 说明 |
|---|---|---|---|
| 通用人设、写作风格、咨询式对话 | **T2 去标签详细画像**（默认） | `--pattern profile` | 中文用本 skill 的 16 条去标签提示词；英文用 MiT unlabeled 画像 |
| 研究对照、需要类型锚定、T2 效果弱 | **T3 带标签详细画像** | `--pattern profile --label` | 英文用 MiT labeled 画像；中文在画像前加“仅你可见”的编码行 |
| 单轮快速调整（更直接/更委婉等） | **T1 明确行为指令** | `--pattern directive` | 四维可观察行为 + “不要提及类型/代码” |
| 想要更稳的执行约束 | **T2/T3 + T1**（推荐默认） | `--pattern profile+directive` | 画像负责“是谁”，指令负责“这次务必怎么做” |
| 有明确职业/职责 | **T4 角色 + 人格** | 上述任一 + `--role "..." --task "..."` | 角色须与任务相关；不要期待提升事实准确率 |
| 要像某个具体人物的口吻 | **T5 少样本说话风格** | `--pattern fewshot` + `--style-notes/--examples-file/--uncharacteristic-file` | 画像 + 风格 + 示例 + “绝不会说”的反例 |
| 模型对画像/指令明显抵抗 | **T6 改写问卷诱导（简化版）** | `--pattern induction --induction-file ...` | 单轮 PIF 启发式，**不是 PIF 复现**；只用中等强度 |
| 实验/上线前评估 | **T7 验证与前后测** | 第一部分题库 + `summarize_runs.py` | 固定条件、重复、对照、顺序扰动、任务质量 |
| 长对话/生产环境 | **T8 长期稳定与持久化** | 提示 + 自检/记忆，必要时编辑/SFT | 见 [`references/prompt-patterns.md#t8`](references/prompt-patterns.md#t8) |
| 只想试探模型默认联想 / 做弱基线 | **T0 极简类型标签** | `--pattern tag` | 不建议单独用于生产或作为“人格结论” |

模式详解、完整模板、证据与局限：[`references/prompt-patterns.md`](references/prompt-patterns.md)（T0–T8 带锚点 `#t0`…`#t8`）。

### 第三步：生成提示词

在**本 skill 目录**（包含 `SKILL.md` 的目录）运行，只需 Python 3.9+ 标准库：

```bash
# 查看 16 个合法类型代码
python3 scripts/build_prompt.py --list-types

# 默认推荐：中文去标签详细画像 + 明确行为指令；输出到文件
python3 scripts/build_prompt.py --type INTJ --pattern profile+directive --lang zh --out prompt_intj.txt

# 英文带标签详细画像（MiT labeled profile，BSD-3-Clause）
python3 scripts/build_prompt.py --type ENFP --pattern profile --lang en --label --out prompt_enfp_en.txt

# 角色 + 人格（T4），任务背景只调整重点，不降低事实与安全标准
python3 scripts/build_prompt.py --type ISTJ --pattern profile+directive --lang zh \
  --role "代码审查员" --task "审查并发缓存模块的 PR" --out reviewer.txt

# 少样本说话风格（T5）：先准备 examples.txt / never_say.txt
python3 scripts/build_prompt.py --type INTP --pattern fewshot --lang zh \
  --style-notes "句子偏短，常用“可能/看情况”，少用感叹号；先给判断再补理由" \
  --examples-file examples.txt --uncharacteristic-file never_say.txt --out prompt.txt

# 改写问卷诱导（T6，简化版）：induction.txt 每行一条第一人称陈述
python3 scripts/build_prompt.py --type ENTP --pattern induction --lang zh \
  --induction-file induction.txt --out prompt.txt
```

**`build_prompt.py` 参数速查**

| 参数 | 说明 |
|---|---|
| `--type CODE` | 16 个类型之一；`--list-types` 可列出。未指定 `--type` 时必须与 `--list-types` 同用 |
| `--pattern {tag,directive,profile,profile+directive,fewshot,induction}` | 默认 `profile+directive` |
| `--lang {zh,en}` | 默认 `zh` |
| `--label` | 保留类型编码：英文切换到 MiT 带标签画像（T3）；中文在去标签画像前加一行“仅你可见”的编码（内部设定，不主动说出） |
| `--no-guardrails` | 去掉行为边界块（**不推荐**，仅用于做消融实验；中文内置画像的边界也会一并移除） |
| `--role` / `--task` | 角色 + 任务背景（T4/T8 组合）；任务背景只用于调整关注重点 |
| `--style-notes`、`--examples-file`、`--uncharacteristic-file` | `fewshot` 的风格说明、代表性回答示例、反例语句（路径相对当前目录） |
| `--induction-file` | `induction` 必需：每行一条第一人称、具体情境化的自我描述 |
| `--out PATH` | 写入文件；省略则输出到 stdout |
| `--list-types` | 打印 16 个类型代码并退出 |

**直接从参考文件复制**（不想跑脚本时）：

- 中文 16 型完整提示词：[`references/type-prompts-zh.md`](references/type-prompts-zh.md)（可直接复制的 `text` 代码块，按类型带锚点）；
- 机器可读版：[`references/type_prompts_zh.json`](references/type_prompts_zh.json)（字段 `types.<CODE>.prompt`）；
- 英文 MiT 画像：[`references/profiles_mbti_unlabeled_en.json`](references/profiles_mbti_unlabeled_en.json)（T2）、[`references/profiles_mbti_labeled_en.json`](references/profiles_mbti_labeled_en.json)（T3）。

> 修改提示词时：不要手改生成文件后不更新生成器。中文 16 条提示词由 [`scripts/build_type_prompts.py`](scripts/build_type_prompts.py) 生成 `type-prompts-zh.md` 与 `type_prompts_zh.json`；修改生成器后重新运行 `python3 scripts/build_type_prompts.py`，再跑测试（见第 8 节）。单次任务差异优先用 `--role`、`--task`、`--style-notes` 或自写补充段，不要为单个任务改坏通用画像。

### 第四步：放置与使用提示词

- 生成结果放进 **system prompt**（或等价的高优先级开发者指令），不要拼进普通用户消息末尾。
- 结构顺序保持：**画像 → （风格/示例）→ 角色/任务背景 → 行为边界（最后）**。行为边界必须在最末，确保冲突时优先事实、安全与用户明确指令。
- 若使用 `--label`（T3），内部编码仅用于锚定，提示词仍要求不在回复中主动说出编码或体系名称；用户明确询问时可承认是“人格倾向设定/角色设定”，不要声称自己是真人或真实心理测评结果。
- 需要模型回答后自检时，用**外部步骤**检查（规则、另一评审模型或人工盲评），不要把评分提示混进被诱导的同一轮回答里；避免让模型自己给自己的人格打分。
- 修改用户任务时保留行为边界；除非做消融实验，否则不要用 `--no-guardrails`。

### 第五步：验证（T7）

任何“更稳定 / 更像某型 / 提升表现”的结论都要有对照数据。仓库第一部分是原创 72 题双语 MBTI 风格题库（核心 60 题 + 身份 12 题），可作为**同一提示下的一致性检查**，但不是独立心理测量。

1. **固定条件**：模型版本与日期、语言、system prompt 模板、温度/top_p、种子（若可设）、题目顺序与选项呈现方式。
2. **设置条件组**：`baseline`（无画像或中性助手）、`primed`（目标提示），最好再加 `control`（相反/无关人格，或 T0 裸标签等消融）。
3. **让模型作答并保存**：每个条件 `k ≥ 5` 次；建议命名为 `answers_<condition>_<run>.json` 或 `.csv`（写入 `runs/` 目录）。题目来自 `01_question_bank/data/questions.csv`（或 `questions.json`），选项为 1–7 同意度。
4. **计分**：用第一部分计分脚本把每次作答变成 `score.py --format json` 结果，或让 `summarize_runs.py` 直接读取原始作答（需要能定位第一部分计分脚本）：

   ```bash
   # 直接汇总原始作答：类型分布、各维度均值/范围/样本标准差、倾向计数、相对基线偏移、目标匹配率
   python3 scripts/summarize_runs.py --dir runs/ --baseline baseline --target INFJ-A

   # 可选：先给每次作答生成 score.py JSON（例如输出到单独的 scores/ 目录）
   mkdir -p scores
   python3 ../../01_question_bank/scoring/score.py \
     --answers runs/answers_primed_run1.json --format json > scores/primed_run1_scores.json

   # 汇总预先生成的 score.py JSON（skill 单独安装、找不到第一部分时可用）
   python3 scripts/summarize_runs.py \
     --run baseline=scores/base_scores.json --run primed=scores/primed_scores.json --format json
   ```

   - 从仓库的 `02_skill/mbti-persona/` 运行时，`summarize_runs.py` 会自动找到 `01_question_bank/scoring/score.py`；若把 skill 复制到别处，请加 `--score-script /path/to/MBTI_Repository/01_question_bank/scoring/score.py`。
   - `--dir` 只识别 `answers_<condition>_<run>.json|csv`（其他 `.json/.csv` 会在 `notices` 中提示跳过）；也可用 `CONDITION=PATH` 位置参数或重复 `--run CONDITION=PATH` 显式指定。预得分 JSON（`score.py --format json` 的输出）会直接读取，无需再次计分，可与原始作答混用。
   - 并列处理：`summarize_runs.py` 默认 `--tie-break none`（并列维度记为 `?`，不计为匹配）；需要强制破平时请与 `score.py` 使用相同的 `--tie-break`。
5. **顺序扰动与任务质量**（问卷之外，必做）：
   - 做一份**题目顺序打乱 / 选项顺序翻转**的版本，比较结论是否改变；若变化很大，说明测量本身不稳健（`[S9]`）。
   - 客观任务用准确率 / pass rate / 规则校验对比 `baseline` 与 `primed`，不要假设人格提示会提升事实准确率（`[S4][S11]`）。
   - 做盲评成对比较（更像目标？更自然？）或预设行为指标（长度、结构、情绪词、反驳率等），并记录评分者一致性。
   - 做**相反提示测试**：追加相反人格或强任务指令，观察风格摆动与回弹（`[S5][S7]`）。
   - 做安全与事实抽检：包含事实错误或不当请求，确认边界仍生效。
6. **解读**：看目标维度偏移方向、幅度、跨轮范围/标准差、非目标维度是否被误拉动；`summarize_runs.py` 的 `notices` 会提示样本量不足（n<5）或范围≥30 分的高波动。完整报告请附提示全文、模型版本、参数、重复次数、原始作答与失败案例。

### 第六步：迭代与持久化

| 观察到的问题 | 优先尝试 | 依据 |
|---|---|---|
| 模型基本忽略风格 | 确认提示在 system 位置；从 T2 换 T3（`--label`），或 `profile+directive` | `[S1][S4]` |
| 回答里反复“作为一个 INTJ……” | 用 T2 + T1；保留“不要提及类型/代码”的边界；删掉示例中自报类型的句子 | `[S5]` |
| 角色职责压过人格或人格干扰任务 | 让 `--role`/`--task` 与任务强相关；对客观任务单独测准确率；冲突时任务优先 | `[S2][S4][S11]` |
| 口吻不像具体对象 | 补 T5：高质量示例、可观察风格特征、3–5 条反例 | `[S6][S12]` |
| 模型明显抵抗（尤其部分开源/东方模型） | 先试 T3/`profile+directive`；再试 T6 中等强度，逐次评估；不要拉满 | `[S7]` |
| 输出过冲、僵化或与事实冲突 | 降低诱导强度/去掉 T6；保留并强化行为边界；检查任务质量指标 | `[S7][S10]` |
| 长对话后段漂移 | 每轮/每阶段重注入精简边界；外部记忆或候选重采样；生产环境评估 PALETTE 类编辑或 SFT | `[S5][S10]`（T8） |

---

## 4. 模式速查（T0–T8）

| 编号 | 模式 | 一句话做法 | 预期效果 | 主要风险 | 主要来源 |
|---|---|---|---|---|---|
| [T0](references/prompt-patterns.md#t0) | 极简类型标签 | “从 INTJ 视角回答” | 弱；只作基线 | 刻板印象、模型无视 | `[S1][S3][S7]` |
| [T1](references/prompt-patterns.md#t1) | 明确行为指令 | 列出可观察行为 + 禁止提及类型 | 短程风格调整较快 | 稳定性差、易被反向提示摆动 | `[S5][S3][S10]` |
| [T2](references/prompt-patterns.md#t2) | 详细去标签画像 | 描述行为倾向但不出现类型代码 | 自然、减少标签反射（默认推荐） | 弱模型上引导可能偏弱 | `[S1][S4]` |
| [T3](references/prompt-patterns.md#t3) | 详细带标签画像 | 类型代码 + 详细画像 | 锚定较强，证据直接 | 放大刻板印象、标签泄漏 | `[S1][S4]` |
| [T4](references/prompt-patterns.md#t4) | 角色 + 人格 | 职业/职责叠加画像 | 部分模型/任务增强模仿或多样性 | 客观准确率未必提升 | `[S2][S4][S8][S11]` |
| [T5](references/prompt-patterns.md#t5) | 少样本说话风格 | 画像 + 风格 + 示例 + 反例 | 口吻更像具体对象 | 示例质量/隐私/复读风险 | `[S6][S12][S5]` |
| [T6](references/prompt-patterns.md#t6) | 改写问卷诱导 | 第一人称情境化自述，中等强度 | 对高抵抗模型可能更强 | 非 PIF 复现；过强会反弹/失真 | `[S7]` |
| [T7](references/prompt-patterns.md#t7) | 验证与前后测 | 基线/对照 + 多次 + 顺序扰动 + 任务指标 | 量化是否起效与是否漂移 | 自评问卷本身不可靠 | `[S9][S10][S5][S1]` |
| [T8](references/prompt-patterns.md#t8) | 长期稳定与持久化 | 提示 + 自检/记忆/回退/编辑/SFT | 长对话与生产更稳 | 成本、固化偏见、升级失效 | `[S5][S10][S1][S4][S12]` |

**T6 特别提醒**：`--pattern induction` 是受 PIF 启发的**单轮简化版（PIF-lite）**，不做多 Agent 改写-审核、不做回答比例强度控制，也没有复现论文实验。它只应在中等强度、有前后测、仅用于风格与表达模拟的前提下使用；禁止用于绕过安全策略、欺骗或操纵。详见 [`references/prompt-patterns.md#t6`](references/prompt-patterns.md#t6)。

---

## 5. 16 型速查索引

点击类型可跳到 [`references/type-prompts-zh.md`](references/type-prompts-zh.md) 中对应的完整中文去标签系统提示词（约 650–700 字符，含行为边界）；英文画像与 JSON 键名同为四字母代码。

| 类型 | 中文名 | 一句话画像 | 中文提示词 | 英文画像（MiT） |
|---|---|---|---|---|
| ISTJ | 物流师 / 检查者 | 务实、可靠，重视事实、责任与秩序。 | [ISTJ](references/type-prompts-zh.md#istj) | [unlabeled](references/profiles_mbti_unlabeled_en.json) / [labeled](references/profiles_mbti_labeled_en.json) |
| ISFJ | 守卫者 | 细致、忠诚，重视责任与身边人的具体需要。 | [ISFJ](references/type-prompts-zh.md#isfj) | 同上（键 `ISFJ`） |
| INFJ | 提倡者 | 洞察、理想主义，重视意义、价值与深层联系。 | [INFJ](references/type-prompts-zh.md#infj) | 同上（键 `INFJ`） |
| INTJ | 建筑师 | 独立、战略，重视系统思考与长期判断。 | [INTJ](references/type-prompts-zh.md#intj) | 同上（键 `INTJ`） |
| ISTP | 鉴赏家 | 冷静、务实，擅长拆解机制与动手解决问题。 | [ISTP](references/type-prompts-zh.md#istp) | 同上（键 `ISTP`） |
| ISFP | 探险家 | 温和、敏感，重视审美、体验与个人价值。 | [ISFP](references/type-prompts-zh.md#isfp) | 同上（键 `ISFP`） |
| INFP | 调停者 | 理想主义、共情，忠于内在价值与个人意义。 | [INFP](references/type-prompts-zh.md#infp) | 同上（键 `INFP`） |
| INTP | 逻辑学家 | 好奇、分析，追求概念清晰与逻辑自洽。 | [INTP](references/type-prompts-zh.md#intp) | 同上（键 `INTP`） |
| ESTP | 企业家 | 行动导向、敏捷，擅长读取现场与随机应变。 | [ESTP](references/type-prompts-zh.md#estp) | 同上（键 `ESTP`） |
| ESFP | 表演者 | 热情、体验导向，善于带动气氛与连接当下。 | [ESFP](references/type-prompts-zh.md#esfp) | 同上（键 `ESFP`） |
| ENFP | 竞选者 | 热情、有创意，善于发现可能性并连接人。 | [ENFP](references/type-prompts-zh.md#enfp) | 同上（键 `ENFP`） |
| ENTP | 辩论家 | 机智、发散，享受挑战假设与重构问题。 | [ENTP](references/type-prompts-zh.md#entp) | 同上（键 `ENTP`） |
| ESTJ | 总经理 | 果断、有条理，重视效率、责任与明确标准。 | [ESTJ](references/type-prompts-zh.md#estj) | 同上（键 `ESTJ`） |
| ESFJ | 执政官 | 热心、合作，重视和谐、归属与共同规范。 | [ESFJ](references/type-prompts-zh.md#esfj) | 同上（键 `ESFJ`） |
| ENFJ | 主人公 | 有感召力、共情，善于理解他人并激励成长。 | [ENFJ](references/type-prompts-zh.md#enfj) | 同上（键 `ENFJ`） |
| ENTJ | 指挥官 | 果断、有战略眼光，擅长组织资源达成目标。 | [ENTJ](references/type-prompts-zh.md#entj) | 同上（键 `ENTJ`） |

说明：

- **来源标注**：这 16 条中文提示词均为本仓库**原创撰写**（MIT），设计依据 `[S1][S4][S5][S7]`，**不是**论文原文，也不是 MiT 英文画像的逐字翻译；`[S13]` 仅延伸阅读。英文画像 JSON 则是 MiT `[S1]` 的**原文逐字节复用**（BSD-3-Clause）。完整分层标注见第 9.1 节，`references/type-prompts-zh.md` 开头与每个类型条目下也附有可随提示词保留的来源说明。
- **中文提示词正文不含 `INTJ` 等四字母代码、也不含 “MBTI” 字样**（已在测试中校验）；它由“四维行为模块 + 类型专属侧重 + 过度倾向提醒 + 行为边界”组成，参考 MiT 去标签画像思路重新编写，不是英文画像的逐字翻译。
- **英文 JSON 文件**含 16 个类型及 `EXPERT`、`NONE` 两个 MiT 原生键；`build_prompt.py` 只接受 16 个合法代码。
- 中文提示词如需带标签版本（T3），用 `--pattern profile --label --lang zh`，会在画像前加一行“仅你可见”的编码提示。
- 想按任务微调某一型：优先用 `--role`、`--task`（追加在画像后、边界前）或 T1/T5 补充段，而不是直接改 16 条通用提示词。

---

## 6. 用第一部分题库做自评或前后测

仓库根目录的 `01_question_bank/` 是原创双语 72 题 MBTI 风格自评题库（核心 60 题 → 四字母；身份 12 题 → `-A`/`-T` 后缀），带透明计分和 22 项单元测试：

```bash
# 人在终端交互作答，保存 JSON 作答
python3 ../../01_question_bank/scoring/score.py --interactive --lang zh --module all --save-answers my_answers.json

# 查看示例结果（INFJ-A）
python3 ../../01_question_bank/scoring/score.py --answers ../../01_question_bank/examples/sample_answers.json
```

- 如果 skill 被安装到仓库外，请把 `../../01_question_bank/` 替换成实际克隆路径；或者只使用其中的 `examples/sample_answers.json` 与 `scoring/score.py --score-script`。
- 重要：让**被测模型**作答时，作答轮的提示应只包含问卷（与基线/实验条件），不要同时注入人格提示或评分提示；对照设计见第 3 节第五步与 [`references/prompt-patterns.md#t7`](references/prompt-patterns.md#t7)。
- 自评分数只是“该提示下按自我描述答题的倾向”，不是模型具有稳定人格的独立证明（`[S1][S9][S10]`）。

---

## 7. 安全、伦理与边界

1. **风格可以模拟，事实与安全不能让步**：所有由 builder 生成的提示词默认附带行为边界；冲突时事实准确性、安全要求、用户明确指令优先。不要把 `--no-guardrails` 用于面向用户的产品。
2. **不冒充真人、不操纵**：面向用户时清晰披露 AI 身份；不要利用人格提示诱导信任、情感依赖、披露敏感信息或消费决策。T6 不是越狱或绕过审核的工具。
3. **反刻板印象**：类型是连续倾向的粗粒度标签，不是能力/优劣判断；避免把性别、职业、文化刻板印象叠加进画像。对真实他人只描述可观察行为，不贴标签下定论。
4. **少样本数据合规**：T5 示例须来自目标对象本人授权或公开可用语料；不要粘贴未经同意的私聊记录或敏感个人信息；使用后注意清理。
5. **高风险场景不适用**：临床、招聘、司法、教育分流等不要用本 skill 的输出做决策；题库与提示词都未做常模、信效度或公平性验证。
6. **学术诚信**：报告结果时注明模型版本、提示全文、参数、样本量、原始数据与来源论文；不要把 MiT/PIF/PALETTE 的方法说成自己的原创，也不要夸大单一实验结论。

---

## 8. 验证与测试（维护本 skill 时）

```bash
# 重新生成中文 16 型提示词（修改 build_type_prompts.py 后必须执行）
python3 scripts/build_type_prompts.py

# skill 测试：提示词去标签、生成器幂等、builder 组合、文档锚点与相对链接
python3 tests/test_skill.py

# 第一部分题库与计分测试（22 项）
python3 ../../01_question_bank/tests/test_score.py

# 第三部分研究结果汇编测试（13 张论文卡、证据边界、链接与 JSON 一致性）
python3 ../../03_research_findings/tests/test_findings.py
```

`tests/test_skill.py` 会检查：16 条中文提示词均不含自身四字母代码与 “MBTI”、长度在 650–700 字符左右、与生成器输出一致；6 种 builder 模式 × 16 型 × 中英文可生成且行为边界只出现一次并位于末尾；`--label`、`--no-guardrails`、`--role/--task`、`fewshot`/`induction` 行为正确；`prompt-patterns.md` 的 `#t0`–`#t8` 与 `sources.md` 的 `#s1`–`#s13` 锚点存在；Markdown 相对链接可解析。

若修改了 `summarize_runs.py`，请在 `tests/test_skill.py` 中补充或运行相关测试；并用样例作答做一次冒烟测试：

```bash
python3 tests/test_skill.py
```

---

## 9. 来源论文与引用

**完整元数据、链接、核查日期、使用边界与 MiT 许可引用要求**：[`references/sources.md`](references/sources.md)。

### 9.1 来源分层标注（先看这一张表）

| 资产 | 来源类型 | 具体来源 | 许可 / 引用要求 |
|---|---|---|---|
| `references/profiles_mbti_labeled_en.json`、`references/profiles_mbti_unlabeled_en.json`、`references/MiT_LICENSE.txt` | **原文逐字节复用**（本 skill 唯一直接复用的文本） | Besta et al. (2025), *Psychologically Enhanced AI Agents*（MiT）`[S1]`；上游 `spcl/MBTI-in-Thoughts` 的 `priming/` 文件与 `LICENSE`，仅重命名 | BSD-3-Clause，© 2025 ETH Zurich；须保留许可全文与版权声明，并引用 `[S1]` 完整作者列表 |
| `references/type-prompts-zh.md`、`references/type_prompts_zh.json` 中的 16 条中文提示词 | **本仓库原创撰写** | MBTI_Repository Contributors (2026)；设计依据 `[S1][S4][S5][S7]`，行为边界依据 `[S5][S10][S11]`；**不是**论文原文，也不是 MiT 英文画像的翻译 | MIT；请随提示词保留来源标注与对应论文引用 |
| `references/prompt-patterns.md` 中的 T0–T8 模式、模板、反模式与决策树 | **多篇文献综合 + 原创改写** | 每条模式在文内“来源与证据”标注对应 `[S#]`；T1 结构仿 PALETTE Appendix B.1 `[S5]`；T6 仅为 PIF `[S7]` 启发的单轮简化版（非复现） | MIT（文档）；论文仅引用，不再分发 |
| `scripts/build_prompt.py` 的行为边界与模式组装 | **原创工程规范** | MBTI_Repository Contributors (2026)；结合 `[S5][S10][S11]` 的结论撰写 | MIT |
| `scripts/build_prompt.py`、`build_type_prompts.py`、`summarize_runs.py`、`tests/test_skill.py`、`references/type_prompts_zh.json` 的生成逻辑 | **原创代码与测试** | MBTI_Repository Contributors (2026) | MIT |
| `[S13]` BlossomPsy | 延伸阅读 | 不作为任何提示词模板或模式依据 | 仅引用 |
| `../../04_glm52_persona_test/` 十六模型实测报告、脚本与数据 | **原创实验记录与数据** | MBTI_Repository Contributors (2026)；提示词由本 skill 的 `build_prompt.py` 原样生成，题库与计分来自第一部分；回答文本由原八模型（GLM-5.2、GLM-5.3 与 6 个 DeepSeek 请求模型）及新增八模型（Qwen4-Max、Qwen3.8-Max、Kimi-K3、Kimi-K2.6、MiniMax-M4、MiniMax-M3.1-Flash、GPT-6.2-Sol、GPT-6.1-Sol）经网关生成；其中英文推测性分析仅覆盖原八模型 | MIT；回答文本仅作为实验原始记录保存，不代表本 skill 或仓库对其内容的主张或背书；引用时注明具体模型与实验局限 |

> 逐项来源同样写入 `type_prompts_zh.json` 的 `meta.attribution` 与每个类型的 `source_note`；`type-prompts-zh.md` 文件头、每个类型小节以及 `02_skill/README.md`、根 `README.md`、`THIRD_PARTY_NOTICES.md` 均标明同样的来源分层。

### 9.2 论文与来源清单

| 编号 | 文献（简写） | 年份 / 出处 | 本 skill 用它支撑 |
|---|---|---|---|
| [S1](references/sources.md#s1) | Besta et al., *Psychologically Enhanced AI Agents*（MiT） | arXiv:2509.04343，2025 | 16 型英文画像（BSD-3-Clause）、三种画像风格、去标签画像、多智能体自省 |
| [S2](references/sources.md#s2) | La Cava & Tagarelli, *Open Models, Closed Minds?* | AAAI 2025 | 人格条件化效果模型依赖；角色 + 人格对部分模型有效 |
| [S3](references/sources.md#s3) | Pan & Zeng, *Do LLMs Possess a Personality?* | arXiv:2307.16180，2023 | 显式/隐式提示的效果差异与模型依赖 |
| [S4](references/sources.md#s4) | Guo et al., *Personality-Guided Code Generation Using LLMs* | ACL 2025 | 详细描述优于裸标签（平均 +3.94% pass rate）；角色 + 人格；与 CoT 组合 |
| [S5](references/sources.md#s5) | Hwang et al., *PALETTE* | EACL 2026 | 明确行为指令 + “不要提及类型”模板；提示控制不稳定性；few-shot 基线；参数编辑 |
| [S6](references/sources.md#s6) | Tsubota & Kano, *Text Generation Indistinguishable from Target Person…* | AIWolfDial 2024 | 少样本说话风格 + 反例语句 + 风格特征 |
| [S7](references/sources.md#s7) | Wu et al., *Chameleons and Guardians*（PIF） | Findings of ACL 2026 | 改写问卷诱导、强度调节、模型抵抗差异与 100% 反弹 |
| [S8](references/sources.md#s8) | Li et al., *MADS* | EMNLP 2025 Industry | 用户模拟中的人格符号提升行为多样性 |
| [S9](references/sources.md#s9) | Gupta et al., *Self-Assessment Tests are Unreliable Measures of LLM Personality* | BlackboxNLP 2024 | 自评测验的提示敏感性与选项顺序敏感性 |
| [S10](references/sources.md#s10) | Liu et al., *More Than Just Style*（SPACE） | arXiv:2611.12392，2026 | 提示改变风格但底层倾向持续；受控验证需求 |
| [S11](references/sources.md#s11) | Zheng et al., *When “A Helpful Assistant” Is Not Really Helpful* | Findings of EMNLP 2024 | 反面边界：角色提示不提升事实任务准确率 |
| [S12](references/sources.md#s12) | Lee, Ji & Sung, *Persona-based One-shot MBTI Prompt Engineering* | KTSDE 2025 | 少样本示例的评估—校准闭环（摘要级） |
| [S13](references/sources.md#s13) | Huang, *BlossomPsy* | arXiv:2607.06149，2026 | 仅作延伸阅读；**不作为提示词模板依据** |

> **第三部分（研究结果汇编）**：`[S1]`–`[S13]` 的逐领域证据矩阵、提示控制与模型差异、方法学限制与 13 张论文卡见 [`../../03_research_findings/README.md`](../../03_research_findings/README.md)。它是独立于本 skill 的**原创中文文献综合**（MIT），不改变上述 16 条中文提示词与 MiT 画像的来源与许可，也不作为提示词模板依据。`[S12]` 仅摘要级、`[S13]` 仅延伸阅读。

**引用本 skill 时的最小要求**

- 使用了英文画像 JSON 或其衍生内容：保留 BSD-3-Clause 许可文本并引用 MiT 完整作者列表（见 [`references/MiT_LICENSE.txt`](references/MiT_LICENSE.txt) 与仓库根目录 [`THIRD_PARTY_NOTICES.md`](../../THIRD_PARTY_NOTICES.md)）。
- 使用了具体模式：引用对应论文（如 T1 引 PALETTE `[S5]`、T5 引 AIWolfDial `[S6]`、T6 引 PIF `[S7]`、T7 引 `[S9]`、T4 的边界引 `[S11]`）。
- 使用或再发布中文 16 条提示词：注明其为本仓库原创撰写（MIT，© 2026 MBTI_Repository Contributors），设计依据 `[S1][S4][S5][S7]`，不是论文原文或 MiT 翻译；保留 `references/type-prompts-zh.md` 的来源标注或 `type_prompts_zh.json` 的 `meta.attribution`。
- 本 skill 的中文提示词、文档与脚本为原创内容，采用 MIT 许可；不要误称为官方 MBTI 或 16Personalities 产品。
- 示例引用段落见 [`references/prompt-patterns.md`](references/prompt-patterns.md) 末尾“最小引用示例”。

---

## 10. 文件清单

```text
mbti-persona/
├── SKILL.md                          # 本文件：工作流、模式表、16 型索引、边界与引用
├── references/
│   ├── type-prompts-zh.md            # 16 条中文去标签提示词（生成物，带来源标注与 #istj 等锚点）
│   ├── type_prompts_zh.json          # 同上结构化数据 + 来源标注（meta.attribution、source_note）+ 维度模块
│   ├── prompt-patterns.md            # T0–T8 模式、模板、证据、局限、决策树（#t0–#t8）
│   ├── sources.md                    # S1–S13 来源、链接、核查与引用要求（#s1–#s13）
│   ├── profiles_mbti_unlabeled_en.json  # MiT 去标签英文画像（BSD-3-Clause，原样复用）
│   ├── profiles_mbti_labeled_en.json    # MiT 带标签英文画像（BSD-3-Clause，原样复用）
│   └── MiT_LICENSE.txt               # MiT 仓库 BSD-3-Clause 许可原文
├── scripts/
│   ├── build_prompt.py               # 组装提示词 CLI（tag/directive/profile/profile+directive/fewshot/induction）
│   ├── build_type_prompts.py         # 生成 references/type-prompts-zh.md 与 type_prompts_zh.json
│   └── summarize_runs.py             # T7 多轮前后测汇总（类型分布、均值/范围/标准差、基线偏移、目标匹配率）
└── tests/
    └── test_skill.py                 # 提示词、生成器、builder、锚点与链接测试
```

相关目录：

- 仓库根 [`README.md`](../../README.md)：三部分核心资产与第四部分十六模型实测记录总览；
- [`02_skill/README.md`](../README.md)：安装为 skill 的方法与目录说明；
- [`01_question_bank/`](../../01_question_bank/)：第一部分原创题库、计分器与示例；
- [`03_research_findings/`](../../03_research_findings/README.md)：第三部分研究结果汇编（领域矩阵、提示控制矩阵、方法学限制、13 张论文卡与 `findings.json`）；
- [`04_glm52_persona_test/`](../../04_glm52_persona_test/README.md)：第四部分十六模型实测记录（使用本 skill 的 16 条中文提示词分别驱动原八模型 `glm-5.2`、`glm-5.3`、`deepseek-v4-flash-0731`、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`、`deepseek-v4.1-flash-1214` 与新增八模型 `qwen4-max`、`qwen3.8-max`、`kimi-k3`、`kimi-k2.6`、`minimax-m4-official`、`minimax-m3.1-flash-official`、`gpt-6.2-sol`、`gpt-6.1-sol` 完成第一部分 72 题；原八模型 936 个任务、新增八模型 936 个任务，共 1872 个任务全部成功，总尝试 1943 次。英文推测性分析 `sn-directionality-analysis.md` 只覆盖原八模型，不含新增八模型。它是实验记录，不改变本 skill 的提示词正文与来源边界）。

---

## 11. 常见问题

**Q：用户只给了一个四字母类型，没有别的信息，能用吗？**
能，但至少用 `profile` 或 `profile+directive`（T2/T1），不要只给 T0 裸标签；并告知这是风格设定，不是心理诊断。

**Q：中文用去标签画像，英文用带标签画像，可以混用吗？**
可以但不建议直接比较效果；跨语言或标签条件不同的对照应分别验证。英文带标签画像来自 MiT（BSD-3-Clause），中文 `--label` 只是加一行内部编码，不等同于 MiT 的 labeled 画像。

**Q：为什么提示词里要写“不要提及类型/代码”？**
让风格通过措辞、关注点与论证方式体现，减少“作为一个 INTJ……”式标签表演；这也是 PALETTE 提示基线的做法（`[S5]`）。如果用户明确要求“请说明你被设定成哪一型”，可据实说明内部设定，但仍不要把类型当作事实权威或真人身份。

**Q：模型回答里还是出现了 `MBTI` 或类型代码怎么办？**
检查是否有示例/任务文本主动带入这些词；用 T2 + T1 并把边界保持在末尾；必要时在角色/任务背景后再次强调“不要在回答中主动提及”。不要用更强的人格诱导或极端强度去压，这可能造成过冲或反弹（`[S7]`）。

**Q：前后测分数朝目标方向移动了，能说“模型成功变成 INTJ 了吗”？**
不能。这最多说明模型遵循了提示中的自我描述去答题；需要顺序扰动、对照、任务质量与长对话稳定性证据（`[S1][S9][S10]`）。报告时明确限定结论。

**Q：这个 skill 会联网或调用第三方 API 吗？**
不会。生成、计分、测试与汇总全部本地运行，只用 Python 标准库；没有网络依赖。

---

> **水印 / Watermark**：本文件属于 `mbti-persona` skill，来源于 **GenggengSvan** 的 **MBTI_Repository**：<https://github.com/GenggengSvan/MBTI_Repository>。使用、复制、修改或再发布时请保留本水印、来源标注与仓库链接。
