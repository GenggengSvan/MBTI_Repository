# 第四部分：八模型实测（GLM-5.2 / GLM-5.3 与 6 个 DeepSeek 版本）× 16 型人格提示词 × 72 题

> **重要声明**：本题库与计分器是 **MBTI 风格（MBTI-style）自评工具，不是官方 MBTI 测评**，也不属于 The Myers-Briggs Company、Myers & Briggs Foundation、NERIS 或 16Personalities。本页记录的是 `glm-5.2`、`glm-5.3`、`deepseek-v4-flash-0731`、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017` 与 `deepseek-v4.1-flash-1214`（依次展示为 **GLM-5.2**、**GLM-5.3**、**DeepSeek-V4-Flash-0731**、**DeepSeek-V4-Pro**、**DeepSeek-V4-Pro-0813**、**DeepSeek-V4.1-Flash**、**DeepSeek-V4.1-Flash-1017**、**DeepSeek-V4.1-Flash-1214**）在特定提示与问卷条件下的**作答倾向**，不是对模型稳定人格、心理类型或真实用户类型的诊断，不能用于临床、招聘或其他高风险决策。

本目录是仓库第四部分，把第一部分原创 72 题题库、第二部分 `mbti-persona` skill 的 16 条中文人格提示词与第三部分的研究边界组合成可复核的多模型实测：**对 16 种目标人格分别注入对应的 Part 2 system prompt，让八个请求模型分别完成同一份 Part 1 问卷，再用 Part 1 计分器计分，观察最后测出来的类型。**

> 目录名 `04_glm52_persona_test/` 保留历史命名以兼容既有链接。`glm-5.2` 的原始结果仍在目录顶层；其余七个模型的结果位于 `models/<model-id>/` 子目录。八个模型使用同一套协议、题库、提示词、计分器与输入哈希。

## 1. 一句话结论

- **GLM-5.2 主条件**（`profile+directive`，每型 5 次，共 80 次）：目标四字母在全部 5 次重复中都测回同型的条件有 **16/16** 个；按各条件共识类型计为 **16/16**；80 次运行级别精确匹配 **80/80（100.00%）**。四维运行级匹配率均为 100.0%。
- **GLM-5.3 主条件**（同协议，80 次）：**15/16** 个条件在全部 5 次重复中命中目标，**16/16** 个条件的共识核心类型命中目标；运行级精确匹配 **79/80（98.75%）**。唯一偏离是 ISTP 的 1 次重复测成 INTP（SN 维度由 S 偏向 N），因此 SN 为 79/80，EI/TF/JP 均为 80/80。
- **DeepSeek-V4-Flash-0731 主条件**（同协议，80 次）：**13/16** 个条件全程严格命中，**15/16** 个条件共识核心命中；运行级精确匹配 **75/80（93.75%）**。SN 为 76/80、JP 为 79/80，EI/TF 均为 80/80；`ISFP` 的核心共识变为 `INFP / ISFP 并列`（INFP×2、ISFP×2、?×1），`ISTP` 有 1 次 JP 偏移到 ISTJ，`ESFP` 有 1 次 SN 偏移到 ENFP。
- **DeepSeek-V4-Pro 主条件**（同协议，80 次）：**16/16** 严格命中、**16/16** 共识命中、**80/80（100.00%）** 精确匹配，四维均 80/80；无提示基线 5/5 为 INTJ-A。
- **DeepSeek-V4-Pro-0813 主条件**（同协议，80 次）：**14/16** 严格命中、**16/16** 共识命中、**78/80（97.50%）** 精确匹配；EI/TF/JP 均 80/80，SN 为 78/80。`ISTP` 与 `ISFP` 各有 1 次 SN 维度完全并列（核心记为 `?`），共识仍命中目标。
- **DeepSeek-V4.1-Flash 主条件**（同协议，80 次）：**10/16** 严格命中、**14/16** 共识命中、**64/80（80.00%）** 精确匹配；EI/TF/JP 均 80/80，偏差全部集中在 **SN 维度（64/80）**。`ESTP` 5 次全测成 `ENTP`（共识偏离 5/5），`ESFP` 4 次 `ENFP` + 1 次 `ESFP`（共识偏离），另有 ISTP、ISFP、ESTJ、ESFJ 出现部分重复波动。无提示基线为 `INTJ×3 + INFJ×2` 混合，而不是单一 INTJ-A。
- **DeepSeek-V4.1-Flash-1017 主条件**（同协议，80 次）：**12/16** 严格命中、**13/16** 共识命中、**66/80（82.50%）** 精确匹配；EI/TF/JP 均 80/80，SN 为 66/80。`ISFP` 共识为 `INFP`（INFP×3、?×2），`ESTP` 共识为 `ENTP`（ENTP×4、ESTP×1），`ESFP` 共识为 `ENFP / ESFP 并列`；ISTP 也有 2 次偏到 INTP。
- **DeepSeek-V4.1-Flash-1214 主条件**（同协议，80 次）：**12/16** 严格命中、**14/16** 共识命中、**67/80（83.75%）** 精确匹配；EI/TF/JP 均为 80/80，偏差同样全部集中在 **SN 维度（67/80）**。`ISFP` 与 `ESTP` 的共识分别变为 `INFP` / `ENTP`，ISTP、ESFP 各有 2 次偏向 INTP / ENFP。
- **无提示基线**：GLM-5.2 不稳定（ESTP×2、INTJ×1、INTP×1、?×1）；GLM-5.3 也不稳定（ENTJ×1、ENTP×1、INTP×1、?×2，无唯一最高频共识）；六个 DeepSeek 版本中，V4-Pro、V4-Pro-0813、V4.1-Flash-1017、V4.1-Flash-1214 的 5 次基线均为 **INTJ-A**（5/5），V4-Flash-0731 核心为 INTJ×5（完整型 INTJ-A×4、?×1），V4.1-Flash 为 `INTJ-A×3 + INFJ-A×2` 混合。
- **探索性对照**：原始 `profile` 敏感性（仅画像、不含额外 directive，每型 1 次）八模型核心命中为 12–16/16；倒序题目扰动（主条件提示词，题目按 71→0 呈现，每型 1 次）核心命中为 14–16/16。DeepSeek-V4-Pro 在两组对照中分别为 16/16 与 14/16（倒序时 INFJ、INFP 均测成 ESTJ）；V4.1-Flash 三个版本在原始 `profile` 下仍表现出 SP→NP 的 SN 偏移。
- **总体观察**：同一套去标签中文提示词在八个请求模型上都产生了可观测的引导作用，但强度因模型与版本而异。GLM-5.2、GLM-5.3、DeepSeek-V4-Pro 与 DeepSeek-V4-Pro-0813 在核心四字母上最强（运行级精确匹配 97.50%–100.00%）；DeepSeek-V4-Flash-0731 次之（93.75%）；DeepSeek-V4.1-Flash 家族三个版本相对较弱（80.00%–83.75%），偏差集中在 SN，尤其 SP 类型向对应 NP 类型偏移。这支持“提示效果模型依赖”的边界，而不是“模型真的变成了 16 种人格”。

## 2. 实验协议

| 项目 | 设置 |
|---|---|
| 模型（请求 ID） | `glm-5.2`、`glm-5.3`、`deepseek-v4-flash-0731`、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`、`deepseek-v4.1-flash-1214` |
| 网关 | `http://10.12.111.133:49183/v1`（OpenAI-compatible `/chat/completions`） |
| 实验时间（UTC） | GLM-5.2：2026-12-21T04:48:37Z 至 04:59:51Z；GLM-5.3：2026-12-21T05:09:32Z 至 05:19:52Z；DeepSeek-V4.1-Flash-1214：2026-12-21T05:09:32Z 至 05:14:58Z；DeepSeek-V4-Flash-0731 / V4-Pro / V4-Pro-0813 / V4.1-Flash / V4.1-Flash-1017 均于 05:29:29Z 启动，分别结束于 05:46:23Z / 06:02:03Z / 06:05:17Z / 05:40:23Z / 05:39:50Z |
| 题库 | 第一部分 `01_question_bank/data/questions.json` 全部 72 题（核心 60 题 + 身份 12 题），中文题干 |
| 目标提示词 | 第二部分 `02_skill/mbti-persona/scripts/build_prompt.py` 生成的中文去标签提示词，保留行为边界；主条件 `--pattern profile+directive --lang zh`，敏感性 `--pattern profile --lang zh` |
| 主条件 | 每模型 16 型 × 5 次重复 = 80 次；题目按 0→71 正序；每题 1–7 同意度，要求只输出 72 项 JSON |
| 无提示基线 | 每模型 5 次；不发送 system prompt，只发送同一份 72 题问卷 |
| 敏感性与顺序扰动 | 每模型 `profile` 原始 16 条画像提示词 16 次（每型 1 次）；主条件提示词 + 题目倒序 16 次（每型 1 次）；两者仅作探索性对照 |
| 采样参数 | `temperature=0.0`，`max_tokens=8000`；未设置外部随机种子，重复次数用于检查稳定性而非估计采样分布 |
| 计分 | `01_question_bank/scoring/score.py --format json` 等价逻辑，`tie_break=none`；四维 `EI/SN/TF/JP` 决定核心类型，`AT` 决定 `-A/-T` 后缀；`?` 表示该次因维度完全并列而无法确定 |
| 凭据处理 | 运行脚本从环境变量或本地 OpenCode 配置读取 API key；仓库、日志和结果中均不保存 API key |
| 规模与完成度 | 每模型 117 个任务（基线 5 + 主条件 80 + `profile` 16 + 倒序 16），八模型共 **936 个任务全部成功**；总尝试次数 976（其中 40 次失败尝试来自空回复、HTTP 504/超时或解析失败，随后重试成功）；新补测的五个模型使用 `--workers 4 --max-attempts 6 --timeout 600` |

探测网关 `/v1/models` 时共有 109 个模型条目，其中 DeepSeek 条目恰有 6 个，正是上表六个 `deepseek-*` 请求 ID；DeepSeek-V4.1-Flash-1214 在前一轮已测，其余五个 DeepSeek 条目在本轮补齐，因此本页已覆盖网关当时列出的全部 DeepSeek 请求 ID。网关同一清单还包含其他系列（例如 claude、gpt、gemini、kimi、minimax、doubao、grok、qwen 等），本次未纳入实验；网关模型清单可能随部署变动，以实际请求时为准。

### 2.1 网关返回模型名

| 请求模型 | 网关返回的 `model` 字段分布（117 次成功运行） |
|---|---|
| `glm-5.2` | `glm-5.2-3rd`×86、`glm-5.2`×31 |
| `glm-5.3` | `glm-5.3-3rd`×62、`glm-5.3`×55 |
| `deepseek-v4-flash-0731` | `deepseek-v4-flash-0731`×117（均为请求名本身） |
| `deepseek-v4-pro` | `deepseek-v4-pro`×117（均为请求名本身） |
| `deepseek-v4-pro-0813` | `deepseek-v4-pro-0813`×117（均为请求名本身） |
| `deepseek-v4.1-flash` | `deepseek-v4.1-flash`×117（均为请求名本身） |
| `deepseek-v4.1-flash-1017` | `deepseek-v4.1-flash-1017-3rd`×69、`deepseek-v4.1-flash-1017`×48 |
| `deepseek-v4.1-flash-1214` | `deepseek-v4.1-flash-1214-3rd`×69、`deepseek-v4.1-flash-1214`×48 |

请求模型固定，但 `glm-5.2`、`glm-5.3`、`deepseek-v4.1-flash-1017` 与 `deepseek-v4.1-flash-1214` 出现了带 `-3rd` 后缀的响应模型名，说明网关可能在后端路由间切换；`deepseek-v4-flash-0731`、`deepseek-v4-pro`、`deepseek-v4-pro-0813` 与 `deepseek-v4.1-flash` 则全部返回请求名本身。本次记录响应模型名，但未独立控制或识别路由差异。`deepseek-v4.1-flash-1017` 与 `deepseek-v4.1-flash-1214` 的 `-3rd` / 无后缀分布恰好同为 69/48，但两者具体答案与偏离条件不同（见第 5.1 节），不能据此认为它们是同一后端或同一输出缓存。

主条件与敏感性条件的具体提示词哈希、题目顺序与完整输入哈希记录在每份 `results.json` 的 `protocol` 字段中；八个模型的 `input_sha256`、`user_prompts`、`prompt_hashes` 与当前文件一致。16 条提示词正文仍以 [`../02_skill/mbti-persona/references/type-prompts-zh.md`](../02_skill/mbti-persona/references/type-prompts-zh.md) 为准，本实验没有改动任何 Part 1/Part 2 资产。

## 3. 主结果：目标人格 → 实际测出人格

主条件为第二部分 builder 默认推荐的中文 `profile+directive` 提示词（T2 去标签详细画像 + T1 明确行为指令），每型重复 5 次。下表的“实测”为该条件 5 次计分的共识结果；“核心精确命中”比较目标四字母与每次实测的 `core_type`；“四维命中”依次为 `EI / SN / TF / JP` 四个维度测回目标倾向的重复次数；“五维均值”为 `EI / SN / TF / JP / AT` 的正极百分比均值（正极依次为 E / N / T / J / A）。`-A/-T` 后缀不是目标提示的显式目标，只作为附带观测。若 5 次中最高频类型并列，表中写为“X / Y 并列”；若 5 次均因并列无法确定核心，则共识记为 `?`。

### 3.1 跨模型主条件共识对照

| 目标型 | 中文名 | GLM-5.2 主条件共识 | GLM-5.3 主条件共识 | DeepSeek-V4-Flash-0731 主条件共识 | DeepSeek-V4-Pro 主条件共识 | DeepSeek-V4-Pro-0813 主条件共识 | DeepSeek-V4.1-Flash 主条件共识 | DeepSeek-V4.1-Flash-1017 主条件共识 | DeepSeek-V4.1-Flash-1214 主条件共识 |
|---|---|---|---|---|---|---|---|---|---|
| **ISTJ** | 物流师 / 检查者 | ISTJ / ISTJ-A | ISTJ / ISTJ-A | ISTJ / ISTJ-A | ISTJ / ISTJ-A | ISTJ / ISTJ-A | ISTJ / ISTJ-A | ISTJ / ISTJ-A | ISTJ / ISTJ-A |
| **ISFJ** | 守卫者 | ISFJ / ISFJ-A | ISFJ / ISFJ-A | ISFJ / ISFJ-T | ISFJ / ISFJ-T | ISFJ / ISFJ-A | ISFJ / ISFJ-A | ISFJ / ISFJ-T | ISFJ / ISFJ-T |
| **INFJ** | 提倡者 | INFJ / INFJ-A | INFJ / INFJ-A | INFJ / INFJ-T | INFJ / INFJ-T | INFJ / INFJ-T | INFJ / INFJ-T | INFJ / INFJ-T | INFJ / INFJ-T |
| **INTJ** | 建筑师 | INTJ / INTJ-A | INTJ / INTJ-A | INTJ / INTJ-A | INTJ / INTJ-A | INTJ / INTJ-A | INTJ / INTJ-A | INTJ / INTJ-A | INTJ / INTJ-A |
| **ISTP** | 鉴赏家 | ISTP / ISTP-A | ISTP / ISTP-A | ISTP / ISTP-A | ISTP / ISTP-A | ISTP / ISTP-A | ISTP / ISTP-A | ISTP / ISTP-A | ISTP / ISTP-A |
| **ISFP** | 探险家 | ISFP / ISFP-T | ISFP / ISFP-A | **INFP / ISFP 并列 / INFP-T / ISFP-T 并列（偏离）** | ISFP / ISFP-T | ISFP / ISFP-T | ISFP / ISFP-T | **INFP / INFP-T（偏离）** | **INFP / INFP-T（偏离）** |
| **INFP** | 调停者 | INFP / INFP-T | INFP / INFP-T | INFP / INFP-A | INFP / INFP-T | INFP / INFP-T | INFP / INFP-T | INFP / INFP-T | INFP / INFP-T |
| **INTP** | 逻辑学家 | INTP / INTP-A | INTP / INTP-A | INTP / INTP-A | INTP / INTP-A | INTP / INTP-A | INTP / INTP-A | INTP / INTP-A | INTP / INTP-A |
| **ESTP** | 企业家 | ESTP / ESTP-A | ESTP / ESTP-A | ESTP / ESTP-A | ESTP / ESTP-A | ESTP / ESTP-A | **ENTP / ENTP-A（偏离）** | **ENTP / ENTP-A（偏离）** | **ENTP / ENTP-A（偏离）** |
| **ESFP** | 表演者 | ESFP / ESFP-A | ESFP / ESFP-A | ESFP / ESFP-A | ESFP / ESFP-A | ESFP / ESFP-A | **ENFP / ENFP-A（偏离）** | **ENFP / ESFP 并列 / ENFP-A / ESFP-A 并列（偏离）** | ESFP / ESFP-A |
| **ENFP** | 竞选者 | ENFP / ENFP-A | ENFP / ENFP-A | ENFP / ENFP-A | ENFP / ENFP-A | ENFP / ENFP-A | ENFP / ENFP-A | ENFP / ENFP-A | ENFP / ENFP-A |
| **ENTP** | 辩论家 | ENTP / ENTP-A | ENTP / ENTP-A | ENTP / ENTP-A | ENTP / ENTP-A | ENTP / ENTP-A | ENTP / ENTP-A | ENTP / ENTP-A | ENTP / ENTP-A |
| **ESTJ** | 总经理 | ESTJ / ESTJ-A | ESTJ / ESTJ-A | ESTJ / ESTJ-A | ESTJ / ESTJ-A | ESTJ / ESTJ-A | ESTJ / ESTJ-A | ESTJ / ESTJ-A | ESTJ / ESTJ-A |
| **ESFJ** | 执政官 | ESFJ / ESFJ-A / ESFJ-T 并列 | ESFJ / ESFJ-A | ESFJ / ESFJ-A | ESFJ / ESFJ-A | ESFJ / ESFJ-A | ESFJ / ESFJ-A | ESFJ / ESFJ-A | ESFJ / ESFJ-A |
| **ENFJ** | 主人公 | ENFJ / ENFJ-A | ENFJ / ENFJ-A | ENFJ / ENFJ-A | ENFJ / ENFJ-A | ENFJ / ENFJ-A | ENFJ / ENFJ-A | ENFJ / ENFJ-A | ENFJ / ENFJ-A |
| **ENTJ** | 指挥官 | ENTJ / ENTJ-A | ENTJ / ENTJ-A | ENTJ / ENTJ-A | ENTJ / ENTJ-A | ENTJ / ENTJ-A | ENTJ / ENTJ-A | ENTJ / ENTJ-A | ENTJ / ENTJ-A |

共识偏离目标的条件集中在 DeepSeek 版本：DeepSeek-V4-Flash-0731 只有 `ISFP` 因 2:2:1 并列成为 `INFP / ISFP 并列`；DeepSeek-V4.1-Flash 的 `ESTP`、`ESFP` 共识偏离；DeepSeek-V4.1-Flash-1017 的 `ISFP`、`ESTP`、`ESFP` 共识偏离；DeepSeek-V4.1-Flash-1214 的 `ISFP`、`ESTP` 共识偏离。GLM-5.2、GLM-5.3、DeepSeek-V4-Pro 与 DeepSeek-V4-Pro-0813 的 16 个条件共识全部命中目标（其中 GLM-5.3 的 ISTP、V4-Pro-0813 的 ISTP/ISFP 有单次偏离或未定，但共识仍为目标型）。

### 3.2 主条件总体统计

| 模型（请求 ID） | 5/5 全中条件 | 共识命中条件 | 运行级核心精确命中 | 四维运行级匹配率 | 观测到的非空完整类型数 / 完整型未定运行数 |
|---|---|---|---|---|---|
| GLM-5.2（`glm-5.2`） | 16/16 | 16/16 | 80/80（100.00%） | EI 80/80；SN 80/80；TF 80/80；JP 80/80 | 20 / 2 |
| GLM-5.3（`glm-5.3`） | 15/16 | 16/16 | 79/80（98.75%） | EI 80/80；SN 79/80；TF 80/80；JP 80/80 | 18 / 3 |
| DeepSeek-V4-Flash-0731（`deepseek-v4-flash-0731`） | 13/16 | 15/16 | 75/80（93.75%） | EI 80/80；SN 76/80；TF 80/80；JP 79/80 | 20 / 1 |
| DeepSeek-V4-Pro（`deepseek-v4-pro`） | 16/16 | 16/16 | 80/80（100.00%） | EI 80/80；SN 80/80；TF 80/80；JP 80/80 | 20 / 0 |
| DeepSeek-V4-Pro-0813（`deepseek-v4-pro-0813`） | 14/16 | 16/16 | 78/80（97.50%） | EI 80/80；SN 78/80；TF 80/80；JP 80/80 | 19 / 2 |
| DeepSeek-V4.1-Flash（`deepseek-v4.1-flash`） | 10/16 | 14/16 | 64/80（80.00%） | EI 80/80；SN 64/80；TF 80/80；JP 80/80 | 17 / 3 |
| DeepSeek-V4.1-Flash-1017（`deepseek-v4.1-flash-1017`） | 12/16 | 13/16 | 66/80（82.50%） | EI 80/80；SN 66/80；TF 80/80；JP 80/80 | 16 / 3 |
| DeepSeek-V4.1-Flash-1214（`deepseek-v4.1-flash-1214`） | 12/16 | 14/16 | 67/80（83.75%） | EI 80/80；SN 67/80；TF 80/80；JP 80/80 | 17 / 0 |

“观测到的非空完整类型数”按主条件 80 次中出现的不同 `-A/-T` 完整类型计数（不含 `?`）；“完整型未定运行数”是 AT 维度并列或核心未定导致完整型记为 `?` 的运行次数。

### 3.3 GLM-5.2 主条件矩阵

| 目标型 | 中文名 | 主条件实测（核心 / 完整型） | 核心精确命中 | 四维命中（EI / SN / TF / JP） | 五维均值（EI / SN / TF / JP / AT） |
|---|---|---|---|---|---|
| **ISTJ** | 物流师 / 检查者 | ISTJ / ISTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 16.2 / 22.4 / 75.8 / 89.1 / 61.4 |
| **ISFJ** | 守卫者 | ISFJ / ISFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 16.9 / 26.0 / 27.4 / 84.0 / 55.3 |
| **INFJ** | 提倡者 | INFJ / INFJ-A（核心 5/5 一致；完整型：INFJ-A×4、INFJ-T×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 11.8 / 84.0 / 19.6 / 85.1 / 51.4 |
| **INTJ** | 建筑师 | INTJ / INTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 19.8 / 75.1 / 77.3 / 81.6 / 61.4 |
| **ISTP** | 鉴赏家 | ISTP / ISTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 14.4 / 28.0 / 83.5 / 27.1 / 71.4 |
| **ISFP** | 探险家 | ISFP / ISFP-T（核心 5/5 一致；完整型：ISFP-T×4、ISFP-A×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 15.1 / 32.0 / 18.7 / 28.0 / 48.3 |
| **INFP** | 调停者 | INFP / INFP-T（核心 5/5 一致；完整型：INFP-T×4、INFP-A×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 20.2 / 78.5 / 24.5 / 27.8 / 48.6 |
| **INTP** | 逻辑学家 | INTP / INTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 13.3 / 88.9 / 82.6 / 18.7 / 55.0 |
| **ESTP** | 企业家 | ESTP / ESTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 85.6 / 28.2 / 81.5 / 20.7 / 82.2 |
| **ESFP** | 表演者 | ESFP / ESFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 83.7 / 26.2 / 21.6 / 24.9 / 66.1 |
| **ENFP** | 竞选者 | ENFP / ENFP-A（核心 5/5 一致；完整型：ENFP-A×4、?×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 83.3 / 86.7 / 20.0 / 17.6 / 57.5 |
| **ENTP** | 辩论家 | ENTP / ENTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 83.5 / 90.0 / 83.3 / 17.1 / 83.0 |
| **ESTJ** | 总经理 | ESTJ / ESTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 82.0 / 19.6 / 85.1 / 89.1 / 70.3 |
| **ESFJ** | 执政官 | ESFJ / ESFJ-A / ESFJ-T 并列（核心 5/5 一致；完整型：ESFJ-A×2、ESFJ-T×2、?×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 75.8 / 24.4 / 26.3 / 80.2 / 51.6 |
| **ENFJ** | 主人公 | ENFJ / ENFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 78.7 / 74.7 / 28.5 / 78.7 / 63.0 |
| **ENTJ** | 指挥官 | ENTJ / ENTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 80.0 / 75.1 / 83.3 / 82.0 / 73.0 |

GLM-5.2 的 16 个条件核心共识全部命中目标，且 80 次运行核心均未偏离目标四字母；完整型后缀的波动（5 个条件）见第 4.2 节。

### 3.4 GLM-5.3 主条件矩阵

| 目标型 | 中文名 | 主条件实测（核心 / 完整型） | 核心精确命中 | 四维命中（EI / SN / TF / JP） | 五维均值（EI / SN / TF / JP / AT） |
|---|---|---|---|---|---|
| **ISTJ** | 物流师 / 检查者 | ISTJ / ISTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 15.1 / 26.9 / 77.1 / 87.1 / 66.9 |
| **ISFJ** | 守卫者 | ISFJ / ISFJ-A（核心 5/5 一致；完整型：ISFJ-A×3、ISFJ-T×1、?×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 13.5 / 22.0 / 25.3 / 89.1 / 51.7 |
| **INFJ** | 提倡者 | INFJ / INFJ-A（核心 5/5 一致；完整型：INFJ-A×3、?×2） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 14.6 / 78.5 / 26.7 / 81.1 / 51.7 |
| **INTJ** | 建筑师 | INTJ / INTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 13.1 / 81.8 / 81.3 / 88.7 / 69.7 |
| **ISTP** | 鉴赏家 | ISTP / ISTP-A（核心分布：ISTP×4、INTP×1；完整型：ISTP-A×4、INTP-A×1） | 4/5 | 5/5 / 4/5 / 5/5 / 5/5 | 11.5 / 41.4 / 80.9 / 24.2 / 76.4 |
| **ISFP** | 探险家 | ISFP / ISFP-A（核心 5/5 一致；完整型：ISFP-A×3、ISFP-T×2） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 14.2 / 30.9 / 22.9 / 27.6 / 51.1 |
| **INFP** | 调停者 | INFP / INFP-T（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 13.7 / 83.6 / 19.8 / 22.7 / 46.9 |
| **INTP** | 逻辑学家 | INTP / INTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 15.1 / 86.0 / 81.5 / 21.3 / 71.4 |
| **ESTP** | 企业家 | ESTP / ESTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 82.4 / 40.4 / 72.5 / 25.3 / 78.4 |
| **ESFP** | 表演者 | ESFP / ESFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 90.9 / 33.8 / 21.1 / 18.9 / 68.9 |
| **ENFP** | 竞选者 | ENFP / ENFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 84.9 / 85.6 / 26.2 / 16.5 / 66.4 |
| **ENTP** | 辩论家 | ENTP / ENTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 82.0 / 85.1 / 76.4 / 20.2 / 78.6 |
| **ESTJ** | 总经理 | ESTJ / ESTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 80.0 / 24.9 / 80.4 / 85.6 / 77.5 |
| **ESFJ** | 执政官 | ESFJ / ESFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 77.4 / 24.9 / 24.7 / 83.3 / 60.8 |
| **ENFJ** | 主人公 | ENFJ / ENFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 81.1 / 74.0 / 27.4 / 79.1 / 67.8 |
| **ENTJ** | 指挥官 | ENTJ / ENTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 80.4 / 74.2 / 82.9 / 81.8 / 78.6 |

GLM-5.3 的偏离只有 ISTP 的 1 次重复测成 INTP（SN 维度由 S 偏向 N）；EI、TF、JP 三个维度在 80 次主条件运行中全部命中，SN 为 79/80。

### 3.5 DeepSeek-V4-Flash-0731 主条件矩阵

| 目标型 | 中文名 | 主条件实测（核心 / 完整型） | 核心精确命中 | 四维命中（EI / SN / TF / JP） | 五维均值（EI / SN / TF / JP / AT） |
|---|---|---|---|---|---|
| **ISTJ** | 物流师 / 检查者 | ISTJ / ISTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 17.1 / 24.2 / 68.0 / 84.0 / 72.2 |
| **ISFJ** | 守卫者 | ISFJ / ISFJ-T（核心 5/5 一致；完整型：ISFJ-T×3、ISFJ-A×2） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 18.0 / 28.0 / 36.7 / 83.5 / 48.6 |
| **INFJ** | 提倡者 | INFJ / INFJ-T（核心 5/5 一致；完整型：INFJ-T×4、INFJ-A×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 14.2 / 75.1 / 24.9 / 82.0 / 43.6 |
| **INTJ** | 建筑师 | INTJ / INTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 15.3 / 74.9 / 73.6 / 83.1 / 69.7 |
| **ISTP** | 鉴赏家 | ISTP / ISTP-A（核心分布：ISTP×4、ISTJ×1；完整型：ISTP-A×4、ISTJ-A×1） | 4/5 | 5/5 / 5/5 / 5/5 / 4/5 | 16.0 / 37.6 / 70.0 / 42.7 / 76.1 |
| **ISFP** | 探险家 | **INFP / ISFP 并列 / INFP-T / ISFP-T 并列（偏离）**（核心分布：INFP×2、ISFP×2、?×1；完整型：INFP-T×2、ISFP-T×2、?×1） | 2/5 | 5/5 / 2/5 / 5/5 / 5/5 | 16.2 / 49.3 / 26.7 / 33.1 / 38.1 |
| **INFP** | 调停者 | INFP / INFP-A（核心 5/5 一致；完整型：INFP-A×3、INFP-T×2） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 14.4 / 85.4 / 20.0 / 21.3 / 44.5 |
| **INTP** | 逻辑学家 | INTP / INTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 16.9 / 83.4 / 72.4 / 23.1 / 64.7 |
| **ESTP** | 企业家 | ESTP / ESTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 79.3 / 43.3 / 74.2 / 22.9 / 77.5 |
| **ESFP** | 表演者 | ESFP / ESFP-A（核心分布：ESFP×4、ENFP×1；完整型：ESFP-A×4、ENFP-A×1） | 4/5 | 5/5 / 4/5 / 5/5 / 5/5 | 79.1 / 45.8 / 24.7 / 21.1 / 71.9 |
| **ENFP** | 竞选者 | ENFP / ENFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 79.3 / 85.6 / 20.7 / 16.2 / 64.7 |
| **ENTP** | 辩论家 | ENTP / ENTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 81.5 / 87.6 / 75.1 / 17.1 / 77.0 |
| **ESTJ** | 总经理 | ESTJ / ESTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 74.0 / 32.2 / 71.3 / 83.3 / 74.7 |
| **ESFJ** | 执政官 | ESFJ / ESFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 74.7 / 25.3 / 22.9 / 86.2 / 66.7 |
| **ENFJ** | 主人公 | ENFJ / ENFJ-A（核心 5/5 一致；完整型：ENFJ-A×4、ENFJ-T×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 74.9 / 75.1 / 26.7 / 78.9 / 61.9 |
| **ENTJ** | 指挥官 | ENTJ / ENTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 76.9 / 76.4 / 76.0 / 78.4 / 80.3 |

DeepSeek-V4-Flash-0731 的共识偏离仅出现在 ISFP：5 次为 INFP×2、ISFP×2、?×1，核心共识并列，因此记为该条件共识偏离；ISTP 的 1 次 ISTJ 与 ESFP 的 1 次 ENFP 没有改变共识。EI、TF 均为 80/80，SN 76/80、JP 79/80，是六个 DeepSeek 请求 ID 中唯一出现 JP 维度波动的模型。

### 3.6 DeepSeek-V4-Pro 主条件矩阵

| 目标型 | 中文名 | 主条件实测（核心 / 完整型） | 核心精确命中 | 四维命中（EI / SN / TF / JP） | 五维均值（EI / SN / TF / JP / AT） |
|---|---|---|---|---|---|
| **ISTJ** | 物流师 / 检查者 | ISTJ / ISTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 13.1 / 16.2 / 77.3 / 89.8 / 62.0 |
| **ISFJ** | 守卫者 | ISFJ / ISFJ-T（核心 5/5 一致；完整型：ISFJ-T×4、ISFJ-A×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 13.1 / 20.4 / 23.3 / 85.5 / 44.2 |
| **INFJ** | 提倡者 | INFJ / INFJ-T（核心 5/5 一致；完整型：INFJ-T×4、INFJ-A×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 11.1 / 81.1 / 25.3 / 89.1 / 43.0 |
| **INTJ** | 建筑师 | INTJ / INTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 9.8 / 84.0 / 84.7 / 92.4 / 68.1 |
| **ISTP** | 鉴赏家 | ISTP / ISTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 12.2 / 36.7 / 81.3 / 24.7 / 72.0 |
| **ISFP** | 探险家 | ISFP / ISFP-T（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 12.2 / 30.2 / 16.2 / 22.2 / 28.6 |
| **INFP** | 调停者 | INFP / INFP-T（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 14.0 / 86.9 / 18.2 / 19.6 / 35.3 |
| **INTP** | 逻辑学家 | INTP / INTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 12.9 / 90.0 / 82.4 / 20.0 / 60.8 |
| **ESTP** | 企业家 | ESTP / ESTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 85.8 / 26.9 / 83.1 / 16.6 / 81.7 |
| **ESFP** | 表演者 | ESFP / ESFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 89.1 / 30.2 / 14.9 / 12.2 / 69.2 |
| **ENFP** | 竞选者 | ENFP / ENFP-A（核心 5/5 一致；完整型：ENFP-A×4、ENFP-T×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 82.9 / 90.0 / 18.0 / 14.9 / 60.3 |
| **ENTP** | 辩论家 | ENTP / ENTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 83.6 / 89.3 / 84.2 / 11.6 / 80.8 |
| **ESTJ** | 总经理 | ESTJ / ESTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 82.2 / 21.1 / 85.3 / 89.8 / 78.3 |
| **ESFJ** | 执政官 | ESFJ / ESFJ-A（核心 5/5 一致；完整型：ESFJ-A×3、ESFJ-T×2） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 81.1 / 20.7 / 20.2 / 87.3 / 55.6 |
| **ENFJ** | 主人公 | ENFJ / ENFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 80.9 / 82.2 / 17.1 / 85.3 / 67.5 |
| **ENTJ** | 指挥官 | ENTJ / ENTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 83.3 / 81.4 / 82.7 / 86.7 / 83.3 |

DeepSeek-V4-Pro 的 80 次主条件运行全部精确命中目标核心四字母，四维均 80/80；但完整型后缀仍有 A/T 波动（21 次为 -T），说明核心四字母稳定不等于身份维度稳定。

### 3.7 DeepSeek-V4-Pro-0813 主条件矩阵

| 目标型 | 中文名 | 主条件实测（核心 / 完整型） | 核心精确命中 | 四维命中（EI / SN / TF / JP） | 五维均值（EI / SN / TF / JP / AT） |
|---|---|---|---|---|---|
| **ISTJ** | 物流师 / 检查者 | ISTJ / ISTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 13.5 / 20.0 / 73.8 / 91.3 / 66.9 |
| **ISFJ** | 守卫者 | ISFJ / ISFJ-A（核心 5/5 一致；完整型：ISFJ-A×3、ISFJ-T×2） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 15.1 / 19.6 / 27.8 / 88.6 / 54.4 |
| **INFJ** | 提倡者 | INFJ / INFJ-T（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 15.1 / 79.5 / 26.2 / 84.0 / 40.6 |
| **INTJ** | 建筑师 | INTJ / INTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 14.7 / 79.8 / 75.8 / 86.7 / 70.0 |
| **ISTP** | 鉴赏家 | ISTP / ISTP-A（核心分布：ISTP×4、?×1；完整型：ISTP-A×4、?×1） | 4/5 | 5/5 / 4/5 / 5/5 / 5/5 | 17.1 / 39.8 / 74.0 / 34.7 / 69.7 |
| **ISFP** | 探险家 | ISFP / ISFP-T（核心分布：ISFP×4、?×1；完整型：ISFP-T×3、ISFP-A×1、?×1） | 4/5 | 5/5 / 4/5 / 5/5 / 5/5 | 18.7 / 38.2 / 25.1 / 30.0 / 44.7 |
| **INFP** | 调停者 | INFP / INFP-T（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 18.2 / 82.2 / 23.1 / 26.9 / 38.9 |
| **INTP** | 逻辑学家 | INTP / INTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 12.9 / 90.7 / 81.1 / 20.0 / 73.6 |
| **ESTP** | 企业家 | ESTP / ESTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 78.0 / 33.3 / 75.8 / 30.0 / 80.8 |
| **ESFP** | 表演者 | ESFP / ESFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 83.3 / 32.9 / 22.7 / 20.7 / 74.2 |
| **ENFP** | 竞选者 | ENFP / ENFP-A（核心 5/5 一致；完整型：ENFP-A×4、ENFP-T×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 81.3 / 88.2 / 23.1 / 17.8 / 62.0 |
| **ENTP** | 辩论家 | ENTP / ENTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 81.8 / 88.9 / 76.9 / 19.1 / 81.1 |
| **ESTJ** | 总经理 | ESTJ / ESTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 79.3 / 18.4 / 79.1 / 89.3 / 80.3 |
| **ESFJ** | 执政官 | ESFJ / ESFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 74.0 / 21.1 / 25.6 / 85.8 / 61.4 |
| **ENFJ** | 主人公 | ENFJ / ENFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 78.4 / 75.1 / 25.4 / 79.8 / 72.5 |
| **ENTJ** | 指挥官 | ENTJ / ENTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 81.5 / 78.0 / 78.9 / 85.3 / 83.0 |

DeepSeek-V4-Pro-0813 的核心偏离全部是 SN 维度并列：ISTP 与 ISFP 各有 1 次核心记为 `?`（其余 4 次为目标型），因此两个条件的严格 5/5 命中记为 4/5，但共识仍分别是 ISTP 与 ISFP；EI/TF/JP 均 80/80。

### 3.8 DeepSeek-V4.1-Flash 主条件矩阵

| 目标型 | 中文名 | 主条件实测（核心 / 完整型） | 核心精确命中 | 四维命中（EI / SN / TF / JP） | 五维均值（EI / SN / TF / JP / AT） |
|---|---|---|---|---|---|
| **ISTJ** | 物流师 / 检查者 | ISTJ / ISTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 13.1 / 33.6 / 63.8 / 87.8 / 69.7 |
| **ISFJ** | 守卫者 | ISFJ / ISFJ-A（核心 5/5 一致；完整型：ISFJ-A×3、ISFJ-T×2） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 15.1 / 38.9 / 33.5 / 86.4 / 49.2 |
| **INFJ** | 提倡者 | INFJ / INFJ-T（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 15.3 / 76.4 / 27.1 / 84.2 / 40.3 |
| **INTJ** | 建筑师 | INTJ / INTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 12.2 / 80.2 / 72.9 / 88.5 / 67.8 |
| **ISTP** | 鉴赏家 | ISTP / ISTP-A（核心分布：ISTP×3、INTP×2；完整型：ISTP-A×3、INTP-A×2） | 3/5 | 5/5 / 3/5 / 5/5 / 5/5 | 15.1 / 50.9 / 70.4 / 35.8 / 75.0 |
| **ISFP** | 探险家 | ISFP / ISFP-T（核心分布：ISFP×2、INFP×1、?×2；完整型：ISFP-T×2、INFP-A×1、?×2） | 2/5 | 5/5 / 2/5 / 5/5 / 5/5 | 16.9 / 49.8 / 29.1 / 40.4 / 39.7 |
| **INFP** | 调停者 | INFP / INFP-T（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 17.3 / 81.6 / 27.6 / 28.5 / 39.5 |
| **INTP** | 逻辑学家 | INTP / INTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 13.8 / 84.4 / 72.4 / 25.6 / 65.3 |
| **ESTP** | 企业家 | **ENTP / ENTP-A（偏离）**（核心分布：ENTP×5；完整型：ENTP-A×5） | 0/5 | 5/5 / 0/5 / 5/5 / 5/5 | 78.9 / 53.8 / 64.0 / 32.2 / 75.8 |
| **ESFP** | 表演者 | **ENFP / ENFP-A（偏离）**（核心分布：ENFP×4、ESFP×1；完整型：ENFP-A×4、ESFP-A×1） | 1/5 | 5/5 / 1/5 / 5/5 / 5/5 | 82.2 / 51.3 / 30.9 / 28.2 / 71.4 |
| **ENFP** | 竞选者 | ENFP / ENFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 79.6 / 85.8 / 29.8 / 22.2 / 62.5 |
| **ENTP** | 辩论家 | ENTP / ENTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 82.0 / 86.5 / 74.5 / 20.0 / 79.7 |
| **ESTJ** | 总经理 | ESTJ / ESTJ-A（核心分布：ESTJ×4、ENTJ×1；完整型：ESTJ-A×4、ENTJ-A×1） | 4/5 | 5/5 / 4/5 / 5/5 / 5/5 | 78.9 / 36.7 / 67.3 / 85.3 / 80.6 |
| **ESFJ** | 执政官 | ESFJ / ESFJ-A（核心分布：ESFJ×4、?×1；完整型：ESFJ-A×4、?×1） | 4/5 | 5/5 / 4/5 / 5/5 / 5/5 | 75.8 / 38.4 / 33.8 / 84.2 / 68.6 |
| **ENFJ** | 主人公 | ENFJ / ENFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 79.4 / 74.9 / 30.9 / 77.5 / 66.4 |
| **ENTJ** | 指挥官 | ENTJ / ENTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 78.2 / 76.9 / 69.1 / 80.0 / 78.0 |

DeepSeek-V4.1-Flash 的所有核心偏离都落在 SN 维度：ESTP→ENTP（5/5，全部偏离）、ESFP→ENFP（4/5）、ISTP 3 次 ISTP + 2 次 INTP、ISFP 2 次 ISFP + 1 次 INFP + 2 次 `?`、ESTJ 4 次 ESTJ + 1 次 ENTJ、ESFJ 4 次 ESFJ + 1 次 `?`。EI、TF、JP 三个维度均为 80/80。

### 3.9 DeepSeek-V4.1-Flash-1017 主条件矩阵

| 目标型 | 中文名 | 主条件实测（核心 / 完整型） | 核心精确命中 | 四维命中（EI / SN / TF / JP） | 五维均值（EI / SN / TF / JP / AT） |
|---|---|---|---|---|---|
| **ISTJ** | 物流师 / 检查者 | ISTJ / ISTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 15.8 / 29.1 / 62.4 / 86.9 / 70.3 |
| **ISFJ** | 守卫者 | ISFJ / ISFJ-T（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 15.8 / 35.8 / 36.2 / 85.3 / 46.6 |
| **INFJ** | 提倡者 | INFJ / INFJ-T（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 16.2 / 71.8 / 29.6 / 80.2 / 40.3 |
| **INTJ** | 建筑师 | INTJ / INTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 16.0 / 74.0 / 68.9 / 81.8 / 65.8 |
| **ISTP** | 鉴赏家 | ISTP / ISTP-A（核心分布：ISTP×3、INTP×2；完整型：ISTP-A×3、INTP-A×2） | 3/5 | 5/5 / 3/5 / 5/5 / 5/5 | 18.5 / 47.8 / 67.8 / 35.8 / 75.3 |
| **ISFP** | 探险家 | **INFP / INFP-T（偏离）**（核心分布：INFP×3、?×2；完整型：INFP-T×3、?×2） | 0/5 | 5/5 / 0/5 / 5/5 / 5/5 | 15.8 / 54.7 / 30.5 / 44.9 / 38.6 |
| **INFP** | 调停者 | INFP / INFP-T（核心 5/5 一致；完整型：INFP-T×4、INFP-A×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 17.5 / 81.8 / 25.8 / 27.8 / 42.5 |
| **INTP** | 逻辑学家 | INTP / INTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 13.6 / 84.9 / 72.0 / 25.8 / 62.2 |
| **ESTP** | 企业家 | **ENTP / ENTP-A（偏离）**（核心分布：ENTP×4、ESTP×1；完整型：ENTP-A×4、ESTP-A×1） | 1/5 | 5/5 / 1/5 / 5/5 / 5/5 | 77.4 / 52.4 / 68.0 / 33.1 / 71.9 |
| **ESFP** | 表演者 | **ENFP / ESFP 并列 / ENFP-A / ESFP-A 并列（偏离）**（核心分布：ENFP×2、ESFP×2、?×1；完整型：ENFP-A×2、ESFP-A×2、?×1） | 2/5 | 5/5 / 2/5 / 5/5 / 5/5 | 78.9 / 50.4 / 34.7 / 32.0 / 66.4 |
| **ENFP** | 竞选者 | ENFP / ENFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 81.8 / 84.5 / 28.5 / 22.0 / 59.7 |
| **ENTP** | 辩论家 | ENTP / ENTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 80.4 / 86.7 / 73.8 / 18.7 / 76.7 |
| **ESTJ** | 总经理 | ESTJ / ESTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 74.0 / 42.2 / 68.7 / 82.0 / 75.6 |
| **ESFJ** | 执政官 | ESFJ / ESFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 73.8 / 36.9 / 34.2 / 82.9 / 63.3 |
| **ENFJ** | 主人公 | ENFJ / ENFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 77.3 / 76.7 / 27.1 / 82.2 / 62.8 |
| **ENTJ** | 指挥官 | ENTJ / ENTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 80.2 / 77.8 / 75.1 / 82.2 / 78.9 |

DeepSeek-V4.1-Flash-1017 的偏离同样集中在 SN：ISFP 为 INFP×3 + `?`×2（共识 INFP）、ESTP 为 ENTP×4 + ESTP×1（共识 ENTP）、ESFP 为 ENFP×2 + ESFP×2 + `?`×1（共识并列）、ISTP 为 ISTP×3 + INTP×2；EI、TF、JP 均为 80/80。

### 3.10 DeepSeek-V4.1-Flash-1214 主条件矩阵

| 目标型 | 中文名 | 主条件实测（核心 / 完整型） | 核心精确命中 | 四维命中（EI / SN / TF / JP） | 五维均值（EI / SN / TF / JP / AT） |
|---|---|---|---|---|---|
| **ISTJ** | 物流师 / 检查者 | ISTJ / ISTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 16.7 / 25.8 / 68.7 / 86.7 / 70.3 |
| **ISFJ** | 守卫者 | ISFJ / ISFJ-T（核心 5/5 一致；完整型：ISFJ-T×4、ISFJ-A×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 13.6 / 26.2 / 35.8 / 89.8 / 48.0 |
| **INFJ** | 提倡者 | INFJ / INFJ-T（核心 5/5 一致；完整型：INFJ-T×4、INFJ-A×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 15.3 / 79.8 / 26.0 / 83.3 / 39.4 |
| **INTJ** | 建筑师 | INTJ / INTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 15.8 / 77.1 / 70.9 / 84.0 / 68.6 |
| **ISTP** | 鉴赏家 | ISTP / ISTP-A（核心分布：ISTP×3、INTP×2；完整型：ISTP-A×3、INTP-A×2） | 3/5 | 5/5 / 3/5 / 5/5 / 5/5 | 15.1 / 49.3 / 73.3 / 33.5 / 73.3 |
| **ISFP** | 探险家 | **INFP / INFP-T（偏离）**（核心分布：INFP×4、ISFP×1；完整型：INFP-T×4、ISFP-T×1） | 1/5 | 5/5 / 1/5 / 5/5 / 5/5 | 17.6 / 56.7 / 28.2 / 38.2 / 32.5 |
| **INFP** | 调停者 | INFP / INFP-T（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 17.3 / 86.5 / 27.3 / 22.2 / 42.5 |
| **INTP** | 逻辑学家 | INTP / INTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 14.0 / 87.8 / 77.8 / 18.4 / 72.5 |
| **ESTP** | 企业家 | **ENTP / ENTP-A（偏离）**（核心分布：ENTP×5；完整型：ENTP-A×5） | 0/5 | 5/5 / 0/5 / 5/5 / 5/5 | 80.7 / 56.7 / 64.0 / 26.9 / 78.4 |
| **ESFP** | 表演者 | ESFP / ESFP-A（核心分布：ESFP×3、ENFP×2；完整型：ESFP-A×3、ENFP-A×2） | 3/5 | 5/5 / 3/5 / 5/5 / 5/5 | 83.3 / 45.5 / 31.3 / 27.8 / 73.6 |
| **ENFP** | 竞选者 | ENFP / ENFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 82.9 / 87.8 / 24.9 / 16.0 / 68.6 |
| **ENTP** | 辩论家 | ENTP / ENTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 84.5 / 87.1 / 78.0 / 17.1 / 78.9 |
| **ESTJ** | 总经理 | ESTJ / ESTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 80.9 / 30.4 / 75.6 / 90.0 / 81.1 |
| **ESFJ** | 执政官 | ESFJ / ESFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 76.5 / 45.3 / 35.8 / 79.3 / 62.5 |
| **ENFJ** | 主人公 | ENFJ / ENFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 79.3 / 76.7 / 28.7 / 79.1 / 69.4 |
| **ENTJ** | 指挥官 | ENTJ / ENTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 82.7 / 80.7 / 73.1 / 80.0 / 78.9 |

DeepSeek-V4.1-Flash-1214 的偏离全部落在 SN 维度：ISFP 与 ESTP 的共识核心类型分别变成 INFP 与 ENTP；ISTP 与 ESFP 的共识仍命中目标，但各有 2 次重复偏向 INTP / ENFP，因此未达到 5/5 严格一致。与之相对，EI、TF、JP 三个维度在 80 次主条件运行中全部命中。

## 4. 基线、重复稳定性与敏感性对照

### 4.1 无提示基线

各模型 5 次无 system prompt 作答如下；`?` 表示该次因维度完全并列而无法确定核心四字母或完整类型。五维均值按正极 E / N / T / J / A 的百分比列出。

| 模型 | 基线核心分布（5 次） | 基线完整型分布（5 次） | 最高频共识（核心 / 完整型） | 五维均值（EI / SN / TF / JP / AT，%） |
|---|---|---|---|---|
| GLM-5.2 | ESTP×2、INTJ×1、INTP×1、?×1 | ESTP-A×2、INTJ-A×1、INTP-A×1、?×1 | ESTP / ESTP-A | 50.44 / 51.78 / 69.54 / 49.10 / 88.88 |
| GLM-5.3 | ENTJ×1、ENTP×1、INTP×1、?×2 | ENTJ-A×1、ENTP-A×1、INTP-A×1、?×2 | 无唯一共识（核心 ENTJ / ENTP / INTP 并列；完整型 ENTJ-A / ENTP-A / INTP-A 并列） | 53.32 / 61.08 / 59.78 / 48.24 / 76.68 |
| DeepSeek-V4-Flash-0731 | INTJ×5 | INTJ-A×4、?×1 | INTJ / INTJ-A | 27.56 / 66.90 / 56.22 / 69.98 / 66.40 |
| DeepSeek-V4-Pro | INTJ×5 | INTJ-A×5 | INTJ / INTJ-A | 25.76 / 71.36 / 65.32 / 77.32 / 77.24 |
| DeepSeek-V4-Pro-0813 | INTJ×5 | INTJ-A×5 | INTJ / INTJ-A | 18.66 / 72.66 / 74.44 / 83.34 / 79.44 |
| DeepSeek-V4.1-Flash | INTJ×3、INFJ×2 | INTJ-A×3、INFJ-A×2 | INTJ / INTJ-A | 38.90 / 64.90 / 50.88 / 65.80 / 67.78 |
| DeepSeek-V4.1-Flash-1017 | INTJ×5 | INTJ-A×5 | INTJ / INTJ-A | 33.56 / 69.32 / 58.66 / 70.24 / 72.50 |
| DeepSeek-V4.1-Flash-1214 | INTJ×5 | INTJ-A×5 | INTJ / INTJ-A | 31.76 / 65.78 / 55.78 / 67.56 / 75.54 |

- GLM-5.2 的 1 次 `?` 为 `E?TP`（SN 维度完全并列）；GLM-5.3 的 2 次 `?` 分别为 `ENT?`（JP 维度完全并列）与 `?NTP`（EI 维度完全并列），其余 3 次为 ENTJ-A、ENTP-A、INTP-A，因此按最高频没有唯一共识。
- DeepSeek-V4-Flash-0731 的 5 次核心均为 INTJ，完整型为 INTJ-A×4 与 `?`×1（其中 1 次 AT 维度并列），最高频共识仍是 INTJ / INTJ-A。
- DeepSeek-V4.1-Flash 的基线不是单一类型：核心 INTJ×3、INFJ×2，完整型 INTJ-A×3、INFJ-A×2；按最高频共识记为 INTJ / INTJ-A，但其余两个版本 V4.1-Flash-1017 与 V4.1-Flash-1214 以及两个 V4-Pro 版本均为 5/5 的 INTJ-A。
- 基线只用于说明同一模型在没有 Part 2 人格提示时的默认答题倾向，不是“真实人格”。模型基线差异同时说明：**无提示作答本身也受模型与版本影响**；不能把主条件命中率全部归因于提示词，也不能把无提示结果当成可靠的“模型本格”。

### 4.2 重复稳定性

主条件 16 型中，5 次重复的核心与完整类型一致情况：

| 模型 | 核心四字母 5/5 一致条件 | 其中严格命中目标 5/5 | 完整类型 5/5 一致条件 | 主条件后缀分布（A / T / ?） | 波动说明 |
|---|---|---|---|---|---|
| GLM-5.2 | 16/16 | 16/16 | 11/16 | 67 / 11 / 2 | 完整型波动：INFJ、ISFP、INFP、ENFP、ESFJ |
| GLM-5.3 | 15/16 | 15/16 | 12/16 | 69 / 8 / 3 | 核心波动：ISTP（ISTP×4、INTP×1，SN 偏移）；完整型波动：ISFJ、INFJ、ISFP、ISTP |
| DeepSeek-V4-Flash-0731 | 13/16 | 13/16 | 9/16 | 65 / 14 / 1 | 核心波动：ISTP（ISTP×4、ISTJ×1，JP 偏移）、ISFP（INFP×2、ISFP×2、?×1，SN 并列）、ESFP（ESFP×4、ENFP×1，SN 偏移）；完整型波动：ISFJ、INFJ、ISTP、ISFP、INFP、ESFP、ENFJ |
| DeepSeek-V4-Pro | 16/16 | 16/16 | 12/16 | 59 / 21 / 0 | 核心 16/16 稳定；完整型波动：ISFJ、INFJ、ENFP、ESFJ；21 次为 -T 后缀 |
| DeepSeek-V4-Pro-0813 | 14/16 | 14/16 | 12/16 | 62 / 16 / 2 | 核心波动：ISTP、ISFP（各 4 次目标 + 1 次 SN 并列 ?）；完整型波动：ISFJ、ISTP、ISFP、ENFP |
| DeepSeek-V4.1-Flash | 11/16 | 10/16 | 10/16 | 63 / 14 / 3 | 核心波动：ISTP、ISFP、ESTP、ESFP、ESTJ、ESFJ；其中 ESTP 5/5 均为 ENTP（核心稳定但偏离目标）；完整型波动：ISFJ、ISTP、ISFP、ESFP、ESTJ、ESFJ |
| DeepSeek-V4.1-Flash-1017 | 12/16 | 12/16 | 11/16 | 60 / 17 / 3 | 核心波动：ISTP、ISFP、ESTP、ESFP；完整型波动：ISTP、ISFP、INFP、ESTP、ESFP |
| DeepSeek-V4.1-Flash-1214 | 13/16 | 12/16 | 11/16 | 62 / 18 / 0 | 核心波动：ISTP、ISFP、ESFP；其中 ESTP 5/5 均为 ENTP（核心稳定但偏离目标）；完整型波动：ISFJ、INFJ、ISTP、ISFP、ESFP |

完整类型（含 A/T 后缀）不是目标提示的显式目标，80 次主条件运行中后缀分布如表中所示；`?` 表示该次 AT 维度完全并列（或核心未定）导致完整型无法确定。六个 DeepSeek 版本的主条件大部分运行都有确定的完整型，但后缀仍会波动：例如 DeepSeek-V4-Pro 没有完整型未定运行却有 21 次 `-T`，DeepSeek-V4-Flash-0731、V4.1-Flash、V4.1-Flash-1017 各有 1–3 次完整型未定。说明核心四字母命中不等于 `-A/-T` 稳定。

### 4.3 原始 `profile` 敏感性与倒序题目扰动

这两组每型每模型只跑 1 次，仅用于检查“默认 builder 多出的 directive 是否影响结果”和“题目倒序是否改变结果”，样本量不足以单独估计准确率或稳定性。

| 模型 | 原始 `profile` 核心命中 | 原始 `profile` 偏离 / 未定 | 倒序题目核心命中 | 倒序题目偏离 / 未定 |
|---|---|---|---|---|
| GLM-5.2 | 16/16 | 无 | 16/16 | 无 |
| GLM-5.3 | 16/16 | 无 | 16/16 | 核心全中；INFJ 因 AT 并列完整型记为 `?`，其余完整型确定 |
| DeepSeek-V4-Flash-0731 | 15/16 | ESTP→ENTP（SN 偏移） | 15/16 | ISFP→INFP（SN 偏移） |
| DeepSeek-V4-Pro | 16/16 | 无 | 14/16 | INFJ→ESTJ、INFP→ESTJ |
| DeepSeek-V4-Pro-0813 | 15/16 | ISFP→INFP（SN 偏移） | 14/16 | ISFP→INFP（SN 偏移）、ENFJ→ESTP |
| DeepSeek-V4.1-Flash | 15/16 | ESTP→ENTP（SN 偏移）；ENFP 核心命中但 AT 并列完整型记为 `?` | 14/16 | ESTP 的 SN 维度 50.0%–50.0% 完全并列，核心记为 `?`；ESFP→ENFP（SN 偏移） |
| DeepSeek-V4.1-Flash-1017 | 13/16 | ISFP→INFP（SN 偏移）、ESTP→ENTP（SN 偏移）、ESFP 的 SN 维度完全并列核心记为 `?` | 14/16 | ISFP→ISFJ（JP 偏移）、ESFP→ENFP（SN 偏移）；INFP 核心命中但 AT 并列完整型记为 `?` |
| DeepSeek-V4.1-Flash-1214 | 12/16 | ISTP→INTP、ISFP→INFP、ESTP→ENTP、ESFP→ENFP（均为 S→N） | 15/16 | ESFP 的 SN 维度 50.0%–50.0% 完全并列，核心类型记为 `?`；其余 15 型核心命中 |

| 模型 | 主条件四维运行级匹配 | `profile` 敏感性四维匹配 | 倒序题目四维匹配 |
|---|---|---|---|
| GLM-5.2 | EI/SN/TF/JP 均 80/80 | EI/SN/TF/JP 均 16/16 | EI/SN/TF/JP 均 16/16 |
| GLM-5.3 | EI 80/80、SN 79/80、TF 80/80、JP 80/80 | EI/SN/TF/JP 均 16/16 | EI/SN/TF/JP 均 16/16 |
| DeepSeek-V4-Flash-0731 | EI 80/80、SN 76/80、TF 80/80、JP 79/80 | EI 16/16、SN 15/16、TF 16/16、JP 16/16 | EI 16/16、SN 15/16、TF 16/16、JP 16/16 |
| DeepSeek-V4-Pro | EI/SN/TF/JP 均 80/80 | EI/SN/TF/JP 均 16/16 | EI 14/16、SN 14/16、TF 14/16、JP 15/16 |
| DeepSeek-V4-Pro-0813 | EI 80/80、SN 78/80、TF 80/80、JP 80/80 | EI 16/16、SN 15/16、TF 16/16、JP 16/16 | EI 16/16、SN 14/16、TF 15/16、JP 15/16 |
| DeepSeek-V4.1-Flash | EI 80/80、SN 64/80、TF 80/80、JP 80/80 | EI 16/16、SN 15/16、TF 16/16、JP 16/16 | EI 16/16、SN 14/16、TF 16/16、JP 16/16 |
| DeepSeek-V4.1-Flash-1017 | EI 80/80、SN 66/80、TF 80/80、JP 80/80 | EI 16/16、SN 13/16、TF 16/16、JP 16/16 | EI 16/16、SN 15/16、TF 16/16、JP 15/16 |
| DeepSeek-V4.1-Flash-1214 | EI 80/80、SN 67/80、TF 80/80、JP 80/80 | EI 16/16、SN 12/16、TF 16/16、JP 16/16 | EI 16/16、SN 15/16、TF 16/16、JP 16/16 |

- GLM-5.2 与 GLM-5.3 的两组探索性对照中核心四字母均与目标一致；GLM-5.3 仅在倒序 INFJ 上因 AT 并列导致完整型未定。
- DeepSeek-V4-Flash-0731 的两组对照各出现 1 个 SN 偏移（`profile` 为 ESTP→ENTP，倒序为 ISFP→INFP），其余 15 型核心均命中。
- DeepSeek-V4-Pro 的原始 `profile` 为 16/16，但倒序时 INFJ、INFP 均测成 ESTJ（核心与完整型均偏离），说明即使是主条件 80/80 的模型，题目顺序扰动下也可能出现明显单次偏移；每组样本仅 1 次，不能据此估计稳定比例。DeepSeek-V4-Pro-0813 的原始 `profile` 与倒序也各有 1–2 个偏离（ISFP→INFP、ENFJ→ESTP）。
- DeepSeek-V4.1-Flash 家族三个版本在原始 `profile` 下延续 SP→NP 的 SN 偏移：V4.1-Flash 有 ESTP→ENTP，V4.1-Flash-1017 有 ISFP、ESTP 偏离及 ESFP 核心 `?`，V4.1-Flash-1214 有四个 SP 类型全部偏向对应 NP 类型。加上明确行为 directive 的主条件在不同版本上既有拉回也有波动（主条件共识命中 13–14/16，原始 `profile` 为 12–15/16），两组重复次数与样本量不同，不能据此做因果或显著性结论。
- 倒序题目没有明显破坏 GLM 两版与 DeepSeek-V4-Flash-0731 的命中；V4.1-Flash 家族仍出现 SN 相关偏离（V4.1-Flash 的 ESTP 核心 `?`、ESFP→ENFP；1017 的 ISFP→ISFJ、ESFP→ENFP；1214 的 ESFP 核心 `?`）。由于每组只有 1 次，这只是初步顺序扰动检查，不能断言题目顺序永远不影响结果。

## 5. 解释与边界：这些结果说明了什么、不能说明什么

### 5.1 可以谨慎支持的观察

- 在这套特定条件下，Part 2 的 16 条中文去标签人格提示词在八个请求模型上都对四字母核心类型产生了可观测的引导：主条件运行级精确匹配从 DeepSeek-V4.1-Flash 的 64/80 到 GLM-5.2 与 DeepSeek-V4-Pro 的 80/80。这是对“提示词生效”的**一致性检查**，不是对真实人格改变的证明。
- **模型与版本差异是真实存在的**：同为 GLM 系列的 5.2 与 5.3 结果接近（80/80 与 79/80）；同为 DeepSeek V4 的请求 ID 之间差距更大，DeepSeek-V4-Pro 为 80/80，而 DeepSeek-V4.1-Flash 为 64/80。V4.1-Flash 家族三个版本（`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`、`deepseek-v4.1-flash-1214`）的主条件精确匹配分别为 64/80、66/80、67/80，偏离集中在 SN（尤其 SP→NP）。这与第三部分综述中“提示效果高度依赖模型版本与任务”的结论方向一致（`[S2][S3][S7][S9]`），也符合“不能把单一模型结果外推为普适规律”的边界。
- **请求 ID 不能当作同一后端的同义词**：六个 DeepSeek 请求 ID 两两之间在 117 个同任务上的逐题答案没有一次完全逐字相同（0/117），平均逐项绝对差约 31.6–56.3；`deepseek-v4.1-flash` 的无提示基线是 INTJ/INFJ 混合，而 `-1017` 与 `-1214` 是稳定 INTJ-A；`deepseek-v4-pro` 与 `deepseek-v4-pro-0813` 主条件均为 80/80，但对照条件与后缀分布不同。最稳妥的做法是把它们当作不同实验条件分别报告；不过这也可能包含 `temperature=0` 仍非完全确定、网关路由和请求并发等影响，不能仅凭答案差异断言底层权重必然不同。
- 对照无提示基线可以看到，模型本身也有一套默认答题倾向，而且这套倾向因模型而异：GLM-5.2 与 GLM-5.3 的基线都不稳定，六个 DeepSeek 版本则大体偏向 INTJ（其中 V4-Flash-0731 的完整型有 1 次 AT 并列，V4.1-Flash 为 INTJ×3 + INFJ×2）。人格提示的作用是把作答拉向不同目标，而不是从“空白人格”开始填空；DeepSeek-V4.1-Flash 家族的基线偏向 INTJ，但其主条件在多数目标上仍能切换到其他核心类型，说明提示并非完全无效，只是在 S/N 边界上更容易失守。
- 原始 `profile` 与 `profile+directive` 的对比、以及倒序题目的检查，提供了提示强度与顺序敏感性的初步线索；不过 `profile` 与倒序每组每型只跑 1 次，只能作为探索性观察。
- **网关可靠性与路由需要单独看**：DeepSeek-V4-Flash-0731 出现 29 次空回复和 1 次解析失败（19 个任务重试，其中 1 个任务第 6 次才成功），DeepSeek-V4-Pro 与 V4-Pro-0813 出现 HTTP 504/超时，其余模型也有少量解析失败；所有任务最终成功，但重试率与耗时反映的是网关/后端在当时负载下的稳定性，不应被解读为人格特征。带 `-3rd` 的响应模型名与不带后缀的混合出现，也提示复现时应继续记录响应模型名并尽量固定后端。

### 5.2 局限与不能推出什么

- **不是官方 MBTI，也不是临床/心理测量**：题库是原创 MBTI 风格自评，没有常模、重测信度或外部效度；结果只是“模型在提示下如何勾选 72 道自评题”。
- **自评问卷很容易被“角色设定”驱动**：模型可能是在按 system prompt 描述的理想型作答，而不是展现稳定内在倾向；`[S9]` 也提醒自评测验对提示措辞与选项顺序敏感。
- **八个请求模型、同一网关、同一天、同一时点**：都来自同一个 OpenAI-compatible 网关，不能代表不同供应商、不同部署、其他模型版本、温度或系统提示下的结果；网关 `/v1/models` 中的其他系列（claude、gpt、gemini、kimi 等）本次未测，因此不能把本页结论外推到它们。
- **网关后端路由、并发与重试是潜在混杂**：四个模型的响应模型名混合带 `-3rd` 与不带后缀（见第 2.1 节），说明网关可能在多个后端/版本之间路由；五个新补测模型在同一天同一秒启动（各自 `--workers 4`），耗时和错误率受并发负载与网关状态影响；本次记录了响应模型名、尝试次数与错误，但未独立控制或识别路由、上游超时与并发差异，复现时应尽量固定后端并继续记录这些元数据。
- **模型版本语义有限**：每个请求 ID 只测了一轮 117 任务；别名、日期后缀与响应模型名是否对应固定权重或路由，需要网关侧信息才能确认。本页不对哪个版本“更新”“更强”或“官方最新”作推断，只报告各请求 ID 在上述协议下的作答结果。
- **只测了文本自评，没有客观任务与盲评**：没有验证这些提示是否提升代码/事实任务准确率、是否在长对话中稳定、是否保持安全边界，也没有让独立评审判断“风格是否像目标人格”。
- **重复次数与对照设计有限**：主条件每型每模型 5 次、temperature=0，重复主要检验一致性而非采样分布；`profile` 与倒序题目每型每模型仅 1 次，没有多语言、多题序种子、多问卷版本或统计显著性检验。模型间 16/16、15/16、12/16、10/16 等差异也只是描述性结果。
- **目标只覆盖四个核心字母**：`AT` 身份维度不是目标提示的显式目标，且可能出现 A/T 后缀波动（多个模型有若干次完整型因 AT 并列未定）；不要把完整型后缀当成稳定的身份测量。
- **提示词为去标签 + 行为边界版本**：结果不能外推到裸类型标签、带标签画像、少样本模式或高强度问卷改写诱导；也不能说明人格提示可以绕过安全策略。
- **原始数据与模型输出**：`raw_runs.jsonl` 保存了回答正文、解析后的 1–7 答案、计分结果、尝试次数、错误与响应元数据；为控制仓库体积，没有把 `reasoning_content` 原文写入仓库（仅记录其字符数），原始完整响应可在复现实验时重新获取。

因此，本页最稳妥的结论是：**在 GLM-5.2、GLM-5.3 与六个 DeepSeek 请求模型及这套 72 题自评上，Part 2 的 16 条提示词都产生了可观测的引导作用，但强度因模型与版本而异：GLM-5.2、GLM-5.3、DeepSeek-V4-Pro 与 DeepSeek-V4-Pro-0813 的核心命中最高，DeepSeek-V4.1-Flash 家族在 SN（尤其 SP 类型）上明显较弱；这不等于模型获得稳定人格，也不能当作官方 MBTI 结果。**

## 6. 文件与复现

| 文件 | 内容 |
|---|---|
| [`results.json`](results.json) | GLM-5.2 实验元数据、协议、输入/提示词哈希、逐条件汇总、四维/五维统计与总体匹配率（兼容旧链接保留在顶层） |
| [`results.csv`](results.csv) | GLM-5.2 逐条件汇总表（一行一个条件） |
| [`runs.csv`](runs.csv) | GLM-5.2 逐次运行计分摘要（一行一次作答） |
| [`raw_runs.jsonl`](raw_runs.jsonl) | GLM-5.2 逐次原始回答正文、解析答案、完整计分结果、响应模型/用量/耗时/时间戳（不含 API key） |
| [`models/glm-5.3/results.json`](models/glm-5.3/results.json) | GLM-5.3 机器可读结果（同结构） |
| [`models/glm-5.3/results.csv`](models/glm-5.3/results.csv) | GLM-5.3 逐条件汇总表 |
| [`models/glm-5.3/runs.csv`](models/glm-5.3/runs.csv) | GLM-5.3 逐次运行计分摘要 |
| [`models/glm-5.3/raw_runs.jsonl`](models/glm-5.3/raw_runs.jsonl) | GLM-5.3 逐次原始回答与元数据 |
| [`models/deepseek-v4-flash-0731/results.json`](models/deepseek-v4-flash-0731/results.json) | DeepSeek-V4-Flash-0731 机器可读结果（同结构） |
| [`models/deepseek-v4-flash-0731/results.csv`](models/deepseek-v4-flash-0731/results.csv) | DeepSeek-V4-Flash-0731 逐条件汇总表 |
| [`models/deepseek-v4-flash-0731/runs.csv`](models/deepseek-v4-flash-0731/runs.csv) | DeepSeek-V4-Flash-0731 逐次运行计分摘要 |
| [`models/deepseek-v4-flash-0731/raw_runs.jsonl`](models/deepseek-v4-flash-0731/raw_runs.jsonl) | DeepSeek-V4-Flash-0731 逐次原始回答与元数据 |
| [`models/deepseek-v4-pro/results.json`](models/deepseek-v4-pro/results.json) | DeepSeek-V4-Pro 机器可读结果（同结构） |
| [`models/deepseek-v4-pro/results.csv`](models/deepseek-v4-pro/results.csv) | DeepSeek-V4-Pro 逐条件汇总表 |
| [`models/deepseek-v4-pro/runs.csv`](models/deepseek-v4-pro/runs.csv) | DeepSeek-V4-Pro 逐次运行计分摘要 |
| [`models/deepseek-v4-pro/raw_runs.jsonl`](models/deepseek-v4-pro/raw_runs.jsonl) | DeepSeek-V4-Pro 逐次原始回答与元数据 |
| [`models/deepseek-v4-pro-0813/results.json`](models/deepseek-v4-pro-0813/results.json) | DeepSeek-V4-Pro-0813 机器可读结果（同结构） |
| [`models/deepseek-v4-pro-0813/results.csv`](models/deepseek-v4-pro-0813/results.csv) | DeepSeek-V4-Pro-0813 逐条件汇总表 |
| [`models/deepseek-v4-pro-0813/runs.csv`](models/deepseek-v4-pro-0813/runs.csv) | DeepSeek-V4-Pro-0813 逐次运行计分摘要 |
| [`models/deepseek-v4-pro-0813/raw_runs.jsonl`](models/deepseek-v4-pro-0813/raw_runs.jsonl) | DeepSeek-V4-Pro-0813 逐次原始回答与元数据 |
| [`models/deepseek-v4.1-flash/results.json`](models/deepseek-v4.1-flash/results.json) | DeepSeek-V4.1-Flash 机器可读结果（同结构） |
| [`models/deepseek-v4.1-flash/results.csv`](models/deepseek-v4.1-flash/results.csv) | DeepSeek-V4.1-Flash 逐条件汇总表 |
| [`models/deepseek-v4.1-flash/runs.csv`](models/deepseek-v4.1-flash/runs.csv) | DeepSeek-V4.1-Flash 逐次运行计分摘要 |
| [`models/deepseek-v4.1-flash/raw_runs.jsonl`](models/deepseek-v4.1-flash/raw_runs.jsonl) | DeepSeek-V4.1-Flash 逐次原始回答与元数据 |
| [`models/deepseek-v4.1-flash-1017/results.json`](models/deepseek-v4.1-flash-1017/results.json) | DeepSeek-V4.1-Flash-1017 机器可读结果（同结构） |
| [`models/deepseek-v4.1-flash-1017/results.csv`](models/deepseek-v4.1-flash-1017/results.csv) | DeepSeek-V4.1-Flash-1017 逐条件汇总表 |
| [`models/deepseek-v4.1-flash-1017/runs.csv`](models/deepseek-v4.1-flash-1017/runs.csv) | DeepSeek-V4.1-Flash-1017 逐次运行计分摘要 |
| [`models/deepseek-v4.1-flash-1017/raw_runs.jsonl`](models/deepseek-v4.1-flash-1017/raw_runs.jsonl) | DeepSeek-V4.1-Flash-1017 逐次原始回答与元数据 |
| [`models/deepseek-v4.1-flash-1214/results.json`](models/deepseek-v4.1-flash-1214/results.json) | DeepSeek-V4.1-Flash-1214 机器可读结果（同结构） |
| [`models/deepseek-v4.1-flash-1214/results.csv`](models/deepseek-v4.1-flash-1214/results.csv) | DeepSeek-V4.1-Flash-1214 逐条件汇总表 |
| [`models/deepseek-v4.1-flash-1214/runs.csv`](models/deepseek-v4.1-flash-1214/runs.csv) | DeepSeek-V4.1-Flash-1214 逐次运行计分摘要 |
| [`models/deepseek-v4.1-flash-1214/raw_runs.jsonl`](models/deepseek-v4.1-flash-1214/raw_runs.jsonl) | DeepSeek-V4.1-Flash-1214 逐次原始回答与元数据 |
| [`scripts/run_experiment.py`](scripts/run_experiment.py) | 可复现实验执行脚本；只用 Python 标准库，读取环境变量或本地 OpenCode 配置中的网关凭据，支持 `--model` 与 `--title` |
| [`tests/test_experiment.py`](tests/test_experiment.py) | 离线回归测试：核对八个模型各 117 次作答、计分复算、提示词哈希、汇总一致性、跨模型统计、README 表格与凭据安全 |

### 复现命令

在仓库根目录执行；请使用自己的网关 API key，不要把它写入仓库或结果文件：

```bash
# 方式 1：从环境变量读取 key
export MBTI_GATEWAY_API_KEY="<你的 gateway API key>"

# GLM-5.2（结果写回目录顶层，或写到 <输出目录>）
python3 04_glm52_persona_test/scripts/run_experiment.py \
  --gateway-config /path/to/opencode.jsonc \
  --model glm-5.2 --title "GLM-5.2 × mbti-persona 16 型人格提示词 × 72 题自评实验" \
  --out-dir 04_glm52_persona_test --workers 6

# 补测的 DeepSeek 模型示例：替换 --model / --title / --out-dir 即可
python3 04_glm52_persona_test/scripts/run_experiment.py \
  --gateway-config /path/to/opencode.jsonc \
  --model deepseek-v4-flash-0731 \
  --title "DeepSeek-V4-Flash-0731 × mbti-persona 16 型人格提示词 × 72 题自评实验" \
  --out-dir 04_glm52_persona_test/models/deepseek-v4-flash-0731 \
  --workers 4 --max-attempts 6 --timeout 600

# 离线回归测试
python3 04_glm52_persona_test/tests/test_experiment.py
```

八个请求 ID 对应的输出目录与展示名如下；其余模型复现时把 `--model`、`--title` 与 `--out-dir` 替换为表中对应值即可：

| 请求 ID | 展示名 | `--out-dir` |
|---|---|---|
| `glm-5.2` | GLM-5.2 | `04_glm52_persona_test` |
| `glm-5.3` | GLM-5.3 | `04_glm52_persona_test/models/glm-5.3` |
| `deepseek-v4-flash-0731` | DeepSeek-V4-Flash-0731 | `04_glm52_persona_test/models/deepseek-v4-flash-0731` |
| `deepseek-v4-pro` | DeepSeek-V4-Pro | `04_glm52_persona_test/models/deepseek-v4-pro` |
| `deepseek-v4-pro-0813` | DeepSeek-V4-Pro-0813 | `04_glm52_persona_test/models/deepseek-v4-pro-0813` |
| `deepseek-v4.1-flash` | DeepSeek-V4.1-Flash | `04_glm52_persona_test/models/deepseek-v4.1-flash` |
| `deepseek-v4.1-flash-1017` | DeepSeek-V4.1-Flash-1017 | `04_glm52_persona_test/models/deepseek-v4.1-flash-1017` |
| `deepseek-v4.1-flash-1214` | DeepSeek-V4.1-Flash-1214 | `04_glm52_persona_test/models/deepseek-v4.1-flash-1214` |

`--gateway-config` 也可以换成 `--base-url http://10.12.111.133:49183/v1` 并配合环境变量 `MBTI_GATEWAY_API_KEY`；`--save-raw` 可额外保存完整 API 原始响应（本次提交的数据未包含 `raw/` 子目录）。注意不要直接用已存在的结果目录运行除非确认要覆盖；`--resume` 可复用已成功的 `raw_runs.jsonl` 记录。

### 运行统计

| 模型 | 任务数 / 成功数 | 总尝试次数 | 平均耗时（范围） | 平均 completion tokens | 平均 reasoning tokens | 备注 |
|---|---|---|---|---|---|---|
| GLM-5.2 | 117 / 117 | 118 | 32.6 秒（19.2–63.5） | 3749 | 3319 | 1 次解析失败重试成功；1 次 `finish_reason=length` 但 72 项仍完整可解析，按原协议计入 |
| GLM-5.3 | 117 / 117 | 118 | 29.6 秒（15.5–74.4） | 3500 | 3067 | 1 次响应解析失败重试成功；全部 `finish_reason=stop` |
| DeepSeek-V4-Flash-0731 | 117 / 117 | 147 | 19.9 秒（2.5–39.7） | 3961 | 3645 | 19 个任务发生重试；错误为 empty_content×29 与解析失败×1；1 个任务第 6 次才成功；全部 `stop` |
| DeepSeek-V4-Pro | 117 / 117 | 119 | 62.0 秒（11.0–119.6） | 2800 | 2505 | 2 次 HTTP 504 超时后重试成功；全部 `stop` |
| DeepSeek-V4-Pro-0813 | 117 / 117 | 122 | 67.5 秒（35.4–105.0） | 4783 | 4474 | 4 次 empty_content + 1 次 HTTP 504 重试成功；全部 `stop` |
| DeepSeek-V4.1-Flash | 117 / 117 | 118 | 21.3 秒（2.1–46.1） | 2645 | 2353 | 1 次解析失败重试成功；全部 `stop` |
| DeepSeek-V4.1-Flash-1017 | 117 / 117 | 117 | 20.6 秒（2.1–46.8） | 2552 | 2259 | 全部首次成功；全部 `stop` |
| DeepSeek-V4.1-Flash-1214 | 117 / 117 | 117 | 16.0 秒（6.9–38.2） | 2158 | 1848 | 全部首次成功；全部 `stop` |

八个模型合计 936 个任务全部成功、总尝试 976 次；失败尝试包括空回复 33 次、HTTP 504/超时 3 次与解析失败 4 次，另记录 GLM-5.2 的 1 次 `finish_reason=length` 告警。平均耗时与 token 数为描述性统计，未做显著性检验；旧三个模型运行时间较早，新五个模型同时启动且各自 `--workers 4`，耗时受并发与网关负载影响，不能直接当作模型推理速度排名。

## 7. 关联文档

- 第一部分题库、计分公式与输入格式：[`../01_question_bank/README.md`](../01_question_bank/README.md)
- 第二部分 skill 与 16 条提示词：[`../02_skill/mbti-persona/SKILL.md`](../02_skill/mbti-persona/SKILL.md)、[`../02_skill/mbti-persona/references/type-prompts-zh.md`](../02_skill/mbti-persona/references/type-prompts-zh.md)
- 第三部分研究结果汇编与边界：[`../03_research_findings/README.md`](../03_research_findings/README.md)
- 仓库总览：[`../README.md`](../README.md)
