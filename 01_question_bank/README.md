# 第一部分：16 型人格倾向评估题库

本目录提供一个**原创、双语（中文 / English）、可复核计分**的 MBTI 风格自评题库，用于：

- 自我探索与教学演示；
- 为 LLM 角色提示词（见 [`../02_skill/mbti-persona/`](../02_skill/mbti-persona/)）提供前后测工具；
- 作为可自由修改、再发布（MIT）的开放题库基础。

> 免责声明：本题库是 **MBTI 风格（MBTI-style）** 的自评工具，不是官方 MBTI 测评，也不属于 The Myers-Briggs Company、Myers & Briggs Foundation、NERIS 或 16Personalities。它仅供教育、自我探索与提示词工程实验使用，不能用于临床诊断、招聘筛选或其他高风险决策。

## 1. 文件结构

```text
01_question_bank/
├── README.md                     # 本文件
├── SOURCES.md                    # 外部题库调研、来源与版权说明
├── data/
│   ├── questions.csv             # 72 题题库（适合表格/脚本读取）
│   ├── questions.json            # 同内容 JSON，含元数据、量表与计分说明
│   └── answer_template.csv       # 空白作答模板（id + 中文题干 + response 列）
├── scoring/
│   └── score.py                  # 零依赖 Python 计分器（CLI、交互式、JSON 输出）
├── examples/
│   ├── sample_answers.json       # 示例作答（结果：INFJ-A）
│   └── sample_answers_core.csv   # 仅核心 60 题的 CSV 示例（结果：INFJ）
└── tests/
    └── test_score.py             # 题库一致性、计分、输入解析测试
```

## 2. 快速开始

需要 Python 3.9+，只使用标准库，无需安装第三方包。

### 2.1 交互式作答

```bash
cd 01_question_bank

# 72 题完整版（核心 60 题 + 身份 12 题），结果形如 INFJ-A
python3 scoring/score.py --interactive --lang zh --module all

# 只做核心 60 题（得到 4 字母类型，如 INFJ）
python3 scoring/score.py --interactive --lang zh --module core

# 保存作答以便复测或脚本处理
python3 scoring/score.py --interactive --lang zh --module all --save-answers my_answers.json
```

作答时输入 `1`–`7`，`s` 跳过，`q` 提前结束并查看当前结果。

### 2.2 给已有作答计分

```bash
# 查看示例（JSON，dict[id -> 1..7]）
python3 scoring/score.py --answers examples/sample_answers.json

# 英文报告 + JSON 输出
python3 scoring/score.py --answers examples/sample_answers.json --lang en --format json

# CSV 作答（列：id,response 或 id,response_1_to_7；空值视为未答）
python3 scoring/score.py --answers examples/sample_answers_core.csv
```

示例作答的预期结果：

```text
核心 4 字母类型：INFJ
含身份维度完整类型：INFJ-A
```

### 2.3 运行测试

```bash
python3 tests/test_score.py
```

## 3. 题库设计

| 模块 | 维度 | 题数 | 计分方向 | 说明 |
|---|---|---:|---|---|
| 核心 `core` | `EI` 精力来源（外向 E / 内向 I） | 15 | 8 题指向 E，7 题指向 I | 社交能量、主动性、表达、独处、领导与幕后等 |
| 核心 `core` | `SN` 信息获取（直觉 N / 实感 S） | 15 | 8 题指向 N，7 题指向 S | 抽象/具体、模式/细节、想象/实用、新奇/惯例等 |
| 核心 `core` | `TF` 决策方式（思考 T / 情感 F） | 15 | 8 题指向 T，7 题指向 F | 逻辑/价值、直接/体贴、客观/共情、原则/和睦等 |
| 核心 `core` | `JP` 生活与行动（判断 J / 感知 P） | 15 | 8 题指向 J，7 题指向 P | 计划/随机、清单/灵活、按时/临场、闭合/开放选项等 |
| 身份 `identity` | `AT` 身份认同（坚决 A / 动荡 T） | 12 | 6 题指向 A，6 题指向 T | 自信、担忧、压力反应、反刍、乐观与恢复等（可选） |

设计要点：

1. **全部 72 题为本仓库原创**（2026 年编写），未复制 16Personalities / NERIS / 官方 MBTI 的题目文本；因此可以统一以 MIT 协议再发布。外部题库调研见 [`SOURCES.md`](SOURCES.md)。
2. **双向计分（balanced keying）**：每个维度都同时包含正向题和反向题，降低“一路同意/一路不同意”的默认倾向偏差。例如 `EI` 中“我常常主动和刚认识的人攀谈”指向 E，“进入新群体时我通常等别人先来找我”指向 I。
3. **5 点以上粒度**：使用 7 点李克特量表（1 = 非常不同意，7 = 非常同意），保留中间选项，不强迫二选一；输出连续百分比而不是只给二元类型。
4. **题目交错排列**：核心 60 题按 `EI → SN → TF → JP` 循环交错，避免连续同维度题目引发机械作答；身份 12 题放在最后，可单独使用。
5. **可复核**：每题在 `questions.csv` / `questions.json` 中显式记录 `dimension`、`facet`、`keyed_pole`、`direction`；`tests/test_score.py` 校验方向、题数平衡与计分边界。

### 3.1 数据字段

| 字段 | 说明 |
|---|---|
| `id` | 题目编号，0–71；前 60 题为核心模块，后 12 题为身份模块 |
| `module` | `core` 或 `identity` |
| `dimension` | `EI`、`SN`、`TF`、`JP`、`AT` |
| `facet` | 题目覆盖的细分子面向（用于内容平衡检查） |
| `keyed_pole` | 同意该题所指向的极点字母（`E/I/N/S/T/F/J/P/A/T`） |
| `direction` | `+1` 表示同意推向正极（`E/N/T/J/A`），`-1` 表示同意推向负极（`I/S/F/P/T`） |
| `text_zh` / `text_en` | 中文 / 英文题干 |

> 注意：`keyed_pole = T` 在不同维度含义不同——在 `TF` 中是 Thinking，在 `AT` 中是 Turbulent；请结合 `dimension` 字段读取。

### 3.2 作答格式

- **JSON 列表**：`[5, 6, 4, ...]`，按 `id` 顺序对应题目；`null` 表示跳过。
- **JSON 对象**：`{"0": 5, "1": 6}`、`{"q0": 5}` 或 `{"responses": {...}}`，值必须是 1–7 的整数。
- **CSV**：列包含 `id`（或 `q` / `question_id`）与 `response_1_to_7`（或 `response` / `answer` / `rating` / `score`）；空行或空值视为未答。
- 未答题目不参与该维度计分；但**只有某维度全部题目都作答**，才会给出该维度的确定极点与最终类型。未答完会输出 `?` 和警告。

## 4. 计分规则

对每题作答 `response ∈ {1,…,7}`：

```text
v = response - 4                         # ∈ [-3, 3]
raw_dim = Σ (v × direction)              # 对该维度已作答题求和
max_abs = 3 × 该维度已作答题数
positive_percent = 50 + 50 × raw_dim / max_abs   # 0–100，正极 = E/N/T/J/A
negative_percent = 100 - positive_percent
clarity = 100 × |raw_dim| / max_abs               # 0–100，倾向清晰度
```

- `raw_dim > 0` → 取正极字母（`E` / `N` / `T` / `J` / `A`）；`raw_dim < 0` → 取负极字母（`I` / `S` / `F` / `P` / `T`）。
- `raw_dim == 0` 且该维度已答完 → 记为完全居中/并列（`?`）。默认不强制破平；可用 `--tie-break positive` 或 `--tie-break negative` 指定破平方向。
- 核心 60 题决定 4 字母类型（如 `INFJ`）。身份 12 题完整作答时追加 `-A` 或 `-T`（如 `INFJ-A`）；未答身份题则只输出 4 字母类型。
- 清晰度分级（仅用于阅读辅助）：`≥60%` 强，`30–59.9%` 中等，`10–29.9%` 轻微，`<10%` 接近中立。

计分示例（`examples/sample_answers.json`）：

| 维度 | raw | 正极% | 负极% | 清晰度 | 倾向 |
|---|---:|---:|---:|---:|---|
| E/I | -26 | 21.1 | 78.9 | 57.8% | I 内向 |
| S/N | +32 | 85.6 | 14.4 | 71.1% | N 直觉 |
| T/F | -18 | 30.0 | 70.0 | 40.0% | F 情感 |
| J/P | +16 | 67.8 | 32.2 | 35.6% | J 判断 |
| A/T | +21 | 79.2 | 20.8 | 58.3% | A 坚决 |

结果：核心类型 `INFJ`，完整类型 `INFJ-A`。

### 4.1 边界与解释建议

- **维度是连续谱**：`51%` 与 `95%` 同为“E”，但含义完全不同；请优先看百分比与清晰度，而不是只看 4 个字母。
- **接近 50% 的维度**：可视为“情境性/双向可用”，不要过度解释；可隔一段时间复测或结合具体场景观察。
- **非官方、未做大规模心理测量学验证**：本库为原创教学/工程题库，未建立常模、信度、效度证据；若用于研究，请自行收集样本并报告内部一致性（如 Cronbach's α）、重测信度与结构效度。
- **MBTI 本身存在学术争议**：二分类型会损失信息，且行为受情境影响；请勿把类型当作能力、性格优劣或对他人的刻板标签。
- **LLM 自测不等于人类人格测量**：让模型做自评问卷容易受题目措辞、选项顺序、角色提示影响；详见 [`../02_skill/mbti-persona/references/sources.md`](../02_skill/mbti-persona/references/sources.md) 中的 Gupta et al. (2024)、Hwang et al. (2026) 等。

## 5. 为什么没有直接搬运 16Personalities 的 60 题？

调研中确实找到了可复用的 60 题版本（如 `spcl/MBTI-in-Thoughts` 中的英文题干，以及 `Epsilondelta-ai/claw-mbti` 的另一套英文题干），但存在两类问题：

1. **版权与授权**：16Personalities / NERIS 的题目文本并非开放许可；MiT 仓库的 BSD 许可证覆盖其代码，但不能自动推定覆盖第三方题目文本。
2. **计分键缺失或不可靠**：MiT 的 `mbti_test.csv` 只有题干、没有维度与正反向键，原仓库通过调用 16Personalities 在线接口计分；`claw-mbti` 虽附带维度/方向/权重，但其标注与题干内容多处冲突（例如把“工作风格更接近自发的能量爆发，而不是有组织、持续的努力”标为 `TF`，按语义应属 `J/P`）。

因此本仓库选择**编写并发布一套开放、键控显式、可测试的原创题库**，同时把外部来源与判断依据记录在 [`SOURCES.md`](SOURCES.md) 中，方便使用者自行核对或替换。若你的研究必须使用官方 16Personalities 题目，请直接通过其官网获取并遵守其条款，不要使用本仓库的原创题冒充官方量表。

## 6. 许可与引用

- 本目录的题库文本、文档与脚本以 MIT 许可发布（见仓库根目录 [`../LICENSE`](../LICENSE)）。
- 引用本仓库时可写：

```text
MBTI_Repository Contributors (2026). Original Bilingual 72-Item MBTI-Style
Question Bank and Personality Prompt Skill (Version 1.0.0) [Computer software].
https://github.com/GenggengSvan/MBTI_Repository
```

第二部分（提示词 skill）中引用的第三方论文与 MiT 画像文本另见 [`../THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md) 与 [`../02_skill/mbti-persona/references/sources.md`](../02_skill/mbti-persona/references/sources.md)。
