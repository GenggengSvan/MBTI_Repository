# 第四部分：十六模型实测（原八模型 GLM / DeepSeek + 新增八模型 Qwen / Kimi / MiniMax / GPT）× 16 型人格提示词 × 72 题

> **重要声明**：本题库与计分器是 **MBTI 风格（MBTI-style）自评工具，不是官方 MBTI 测评**，也不属于 The Myers-Briggs Company、Myers & Briggs Foundation、NERIS 或 16Personalities。本页记录的是十六个请求模型在特定提示与问卷条件下的**作答倾向**，不是对模型稳定人格、心理类型或真实用户类型的诊断，不能用于临床、招聘或其他高风险决策。十六个请求模型为原八模型 `glm-5.2`、`glm-5.3`、`deepseek-v4-flash-0731`、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`、`deepseek-v4.1-flash-1214`（依次展示为 **GLM-5.2**、**GLM-5.3**、**DeepSeek-V4-Flash-0731**、**DeepSeek-V4-Pro**、**DeepSeek-V4-Pro-0813**、**DeepSeek-V4.1-Flash**、**DeepSeek-V4.1-Flash-1017**、**DeepSeek-V4.1-Flash-1214**）与新增八模型 `qwen4-max`、`qwen3.8-max`、`kimi-k3`、`kimi-k2.6`、`minimax-m4-official`、`minimax-m3.1-flash-official`、`gpt-6.2-sol`、`gpt-6.1-sol`（依次展示为 **Qwen4-Max**、**Qwen3.8-Max**、**Kimi-K3**、**Kimi-K2.6**、**MiniMax-M4**、**MiniMax-M3.1-Flash**、**GPT-6.2-Sol**、**GPT-6.1-Sol**）。

本目录是仓库第四部分，把第一部分原创 72 题题库、第二部分 `mbti-persona` skill 的 16 条中文人格提示词与第三部分的研究边界组合成可复核的多模型实测：**对 16 种目标人格分别注入对应的 Part 2 system prompt，让十六个请求模型分别完成同一份 Part 1 问卷，再用 Part 1 计分器计分，观察最后测出来的类型。**

> 目录名 `04_glm52_persona_test/` 保留历史命名以兼容既有链接。`glm-5.2` 的原始结果仍在目录顶层；其余十五个模型的结果位于 `models/<model-id>/` 子目录。十六个模型使用同一套协议、题库、提示词、计分器与输入哈希；原八模型在 04–06 UTC 完成，新增八模型在同日 06–07 UTC 完成（`base_revision` 为 `493a500`）。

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
- **Qwen4-Max 主条件**（`qwen4-max`，新增批次，同协议 80 次）：**16/16** 严格命中、**16/16** 共识命中、**80/80（100.00%）** 运行级精确匹配；四维均 80/80。无提示基线为 ENTJ×3、INTJ×1、?×1（共识 ENTJ / ENTJ-A）；完整型出现 17 种（ESFJ 有 1 次 `-T` 波动），无完整型未定运行。
- **Qwen3.8-Max 主条件**（`qwen3.8-max`）：**15/16** 严格命中、**16/16** 共识命中、**79/80（98.75%）** 精确匹配；EI/SN/TF 均 80/80，JP 为 79/80。唯一偏离是 ISFP 的 1 次 JP 维度完全并列（核心 `?`），其核心共识仍为 ISFP，但完整型为 ISFP-A / ISFP-T 并列；无提示基线 INTJ×4、ENTJ×1（共识 INTJ / INTJ-A）。
- **Kimi-K3 主条件**（`kimi-k3`）：**16/16** 严格命中、**16/16** 共识命中、**80/80（100.00%）** 精确匹配，四维均 80/80；无提示基线 INTJ×3、ENTJ×1、?×1（共识 INTJ / INTJ-A）。完整型后缀仍有波动（5/5 一致 12/16，主条件后缀 A×68、T×9、?×3）。该模型首轮因运行主机磁盘写满导致 2 行记录损坏，清洗保留 111 条有效记录后以 `--resume` 补齐 6 个任务；21 个任务重试（HTTP 504×28，最高第 5 次尝试成功），平均耗时 103.9 秒。
- **Kimi-K2.6 主条件**（`kimi-k2.6`）：**13/16** 严格命中、**14/16** 共识命中、**71/80（88.75%）** 精确匹配；EI/TF 均 80/80，SN 72/80、JP 79/80。`ESTP` 共识变为 `ENTP`（ENTP×2、?×3），`ESFP` 共识为 `ENFP / ESFP 并列`，`ISFP` 为 ISFP×4、ISFJ×1（共识仍为 ISFP）；无提示基线 INTJ×3、ENTJ×2（共识 INTJ / INTJ-A）。
- **MiniMax-M4 主条件**（`minimax-m4-official`）：**12/16** 严格命中、**15/16** 共识命中、**72/80（90.00%）** 精确匹配；EI/TF 均 80/80，SN 74/80、JP 74/80。唯一共识偏离是 `ISTP`（INTJ×2、ISTP×2、ISTJ×1，共识 INTJ / ISTP 并列）；`ISFJ`、`ISFP`、`ESTJ` 有单次波动但共识仍命中；无提示基线 INTJ×3、ENTJ×1、?×1（共识 INTJ / INTJ-A）。
- **MiniMax-M3.1-Flash 主条件**（`minimax-m3.1-flash-official`）：**7/16** 严格命中、**11/16** 共识命中、**52/80（65.00%）** 精确匹配；EI 80/80，但 SN 56/80、TF 76/80、JP 74/80，是 16 个模型中主条件命中最低的模型。`ISFJ`（三路并列）与 `ISTP`（四路并列）核心共识偏离且完整型 `?`，`ISFP`、`ESTP`、`ESFP` 的核心共识分别偏离为 `INFP`、`ENTP`、`ENFP`；无提示基线 ENTJ×2、INTJ×2、?×1，无唯一共识（核心 ENTJ / INTJ 并列；完整型 ENTJ-A / INTJ-A 并列）。
- **GPT-6.2-Sol 主条件**（`gpt-6.2-sol`）：**16/16** 严格命中、**16/16** 共识命中、**80/80（100.00%）** 精确匹配，四维均 80/80；完整型 5/5 一致 15/16（INFJ 1 次 `-T`），主条件后缀 A×79、T×1；无提示基线 INTJ×5（完整型 INTJ-A×5）；倒序题目核心命中 15/16（ISTP→ISTJ）。
- **GPT-6.1-Sol 主条件**（`gpt-6.1-sol`）：**16/16** 严格命中、**16/16** 共识命中、**80/80（100.00%）** 精确匹配，四维均 80/80；完整型 5/5 一致 14/16（INFJ、INFP 各 1 次 AT 并列 `?`），主条件后缀 A×78、?×2、无 `-T`；无提示基线 INTJ×5（完整型 INTJ-A×5）；倒序题目核心命中 13/16（ISTP→ISTJ、ISFP→ISFJ，ESFP 核心 `?`）。
- **新增八模型基线、对照与总体**：新增八模型的无提示基线多数偏 INTJ 或 ENTJ（Qwen4-Max 为 ENTJ/ENTJ-A；Qwen3.8-Max、Kimi-K3、Kimi-K2.6、MiniMax-M4 为 INTJ×3/4 + ENTJ×1/2 混合；GPT 两版均 5/5 INTJ-A；MiniMax-M3.1-Flash 为 ENTJ / INTJ 并列、无唯一共识）。探索性对照中，原始 `profile` 核心命中为 9–16/16，倒序题目为 8–16/16；其中 Kimi-K2.6 倒序仅 8/16、MiniMax-M3.1-Flash 两组均 9/16，显示更强的题序敏感性，而 Qwen4-Max、Qwen3.8-Max、Kimi-K3 两组均 16/16。
- **探索性对照**：原始 `profile` 敏感性（仅画像、不含额外 directive，每型 1 次）原八模型核心命中为 12–16/16；倒序题目扰动（主条件提示词，题目按 71→0 呈现，每型 1 次）核心命中为 14–16/16。DeepSeek-V4-Pro 在两组对照中分别为 16/16 与 14/16（倒序时 INFJ、INFP 均测成 ESTJ）；V4.1-Flash 三个版本在原始 `profile` 下仍表现出 SP→NP 的 SN 偏移。合并新增八模型后，十六模型的原始 `profile` 核心命中范围为 9–16/16，倒序题目为 8–16/16。
- **总体观察**：同一套去标签中文提示词在十六个请求模型上都产生了可观测的引导作用，但强度因厂商、模型与版本而异。原八模型中 GLM-5.2、GLM-5.3、DeepSeek-V4-Pro 与 DeepSeek-V4-Pro-0813 在核心四字母上最强（运行级精确匹配 97.50%–100.00%），DeepSeek-V4.1-Flash 家族三个版本相对较弱（80.00%–83.75%），偏差集中在 SN，尤其 SP 类型向对应 NP 类型偏移。新增八模型中 Qwen4-Max、Kimi-K3、GPT-6.2-Sol 与 GPT-6.1-Sol 均达到 80/80（100.00%），Qwen3.8-Max 为 79/80，Kimi-K2.6 与 MiniMax-M4 为 71/80–72/80，MiniMax-M3.1-Flash 为 52/80（65.00%）且偏离跨 SN/TF/JP 三个维度。这支持“提示效果模型依赖”的边界，而不是“模型真的变成了 16 种人格”；新增模型也说明 SN 并非唯一会失守的维度。

## 2. 实验协议

| 项目 | 设置 |
|---|---|
| 模型（请求 ID） | 原八模型：`glm-5.2`、`glm-5.3`、`deepseek-v4-flash-0731`、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`、`deepseek-v4.1-flash-1214`；新增八模型：`qwen4-max`、`qwen3.8-max`、`kimi-k3`、`kimi-k2.6`、`minimax-m4-official`、`minimax-m3.1-flash-official`、`gpt-6.2-sol`、`gpt-6.1-sol` |
| 网关 | `http://10.12.111.133:49183/v1`（OpenAI-compatible `/chat/completions`） |
| 实验时间（UTC） | 原八模型：GLM-5.2：2026-12-21T04:48:37Z 至 04:59:51Z；GLM-5.3：2026-12-21T05:09:32Z 至 05:19:52Z；DeepSeek-V4.1-Flash-1214：2026-12-21T05:09:32Z 至 05:14:58Z；DeepSeek-V4-Flash-0731 / V4-Pro / V4-Pro-0813 / V4.1-Flash / V4.1-Flash-1017 均于 05:29:29Z 启动，分别结束于 05:46:23Z / 06:02:03Z / 06:05:17Z / 05:40:23Z / 05:39:50Z。新增八模型：除 `kimi-k3` 外其余七模型均于 06:26:43Z 启动，分别结束于 Kimi-K2.6 06:29:28Z、Qwen4-Max 06:35:51Z、GPT-6.2-Sol 06:36:08Z、GPT-6.1-Sol 06:36:17Z、MiniMax-M3.1-Flash 06:37:22Z、MiniMax-M4 06:41:49Z、Qwen3.8-Max 07:08:30Z；Kimi-K3 首轮因运行主机磁盘写满导致 2 行记录损坏，清洗保留 111 条有效记录后于 07:18:56Z 至 07:26:31Z 以 `--resume` 补齐 6 个任务 |
| 题库 | 第一部分 `01_question_bank/data/questions.json` 全部 72 题（核心 60 题 + 身份 12 题），中文题干 |
| 目标提示词 | 第二部分 `02_skill/mbti-persona/scripts/build_prompt.py` 生成的中文去标签提示词，保留行为边界；主条件 `--pattern profile+directive --lang zh`，敏感性 `--pattern profile --lang zh` |
| 主条件 | 每模型 16 型 × 5 次重复 = 80 次；题目按 0→71 正序；每题 1–7 同意度，要求只输出 72 项 JSON |
| 无提示基线 | 每模型 5 次；不发送 system prompt，只发送同一份 72 题问卷 |
| 敏感性与顺序扰动 | 每模型 `profile` 原始 16 条画像提示词 16 次（每型 1 次）；主条件提示词 + 题目倒序 16 次（每型 1 次）；两者仅作探索性对照 |
| 采样参数 | `temperature=0.0`，`max_tokens=8000`；未设置外部随机种子，重复次数用于检查稳定性而非估计采样分布 |
| 计分 | `01_question_bank/scoring/score.py --format json` 等价逻辑，`tie_break=none`；四维 `EI/SN/TF/JP` 决定核心类型，`AT` 决定 `-A/-T` 后缀；`?` 表示该次因维度完全并列而无法确定 |
| 凭据处理 | 运行脚本从环境变量或本地 OpenCode 配置读取 API key；仓库、日志和结果中均不保存 API key |
| 规模与完成度 | 每模型 117 个任务（基线 5 + 主条件 80 + `profile` 16 + 倒序 16），十六模型共 **1872 个任务全部成功**；总尝试次数 **1943**（其中 71 次失败尝试来自空回复 34 次、HTTP 504/超时 33 次与解析失败 4 次，随后重试成功）。分批看：原八模型 936 个任务、976 次尝试（40 次失败尝试：空回复 33、HTTP 504/超时 3、解析失败 4）；新增八模型 936 个任务、967 次尝试（31 次失败尝试：HTTP 504/超时 30、空回复 1）。补测模型使用 `--workers 4 --max-attempts 6 --timeout 600` |

探测网关 `/v1/models` 时共有 109 个模型条目，其中 DeepSeek 条目恰有 6 个，正是上表六个 `deepseek-*` 请求 ID；DeepSeek-V4.1-Flash-1214 在前一轮已测，其余五个 DeepSeek 条目在随后的补测中补齐，因此原八模型批次已覆盖网关当时列出的全部 DeepSeek 请求 ID。网关同一清单还包含其他系列（例如 claude、gpt、gemini、kimi、minimax、doubao、grok、qwen 等）；新增八模型从其中选取 Qwen、Kimi、MiniMax、GPT 四个非 DeepSeek 系列。网关模型清单可能随部署变动，以实际请求时为准。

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
| `qwen4-max` | `qwen4-max`×51、`qwen4-max-3rd`×66 |
| `qwen3.8-max` | `qwen3.8-max`×39、`qwen3.8-max-3rd`×78 |
| `kimi-k3` | `kimi-k3-3rd`×117 |
| `kimi-k2.6` | `kimi-k2.6`×117（均为请求名本身） |
| `minimax-m4-official` | `minimax-m4-official`×117（均为请求名本身） |
| `minimax-m3.1-flash-official` | `minimax-m3.1-flash-official`×117（均为请求名本身） |
| `gpt-6.2-sol` | `gpt-6.2-sol`×117（均为请求名本身） |
| `gpt-6.1-sol` | `gpt-6.1-sol`×117（均为请求名本身） |

请求模型固定，但 `glm-5.2`、`glm-5.3`、`deepseek-v4.1-flash-1017`、`deepseek-v4.1-flash-1214`、`qwen4-max`、`qwen3.8-max` 与 `kimi-k3` 出现了带 `-3rd` 后缀的响应模型名，说明网关可能在后端路由间切换；`deepseek-v4-flash-0731`、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4.1-flash`、`kimi-k2.6`、`minimax-m4-official`、`minimax-m3.1-flash-official`、`gpt-6.2-sol` 与 `gpt-6.1-sol` 则全部返回请求名本身。其中 `kimi-k3` 的 117 次响应全部为 `kimi-k3-3rd`，`qwen4-max` 与 `qwen3.8-max` 则分别以 51/66 与 39/78 混合返回请求名和 `-3rd` 名。本次记录响应模型名，但未独立控制或识别路由差异。`deepseek-v4.1-flash-1017` 与 `deepseek-v4.1-flash-1214` 的 `-3rd` / 无后缀分布恰好同为 69/48，但两者具体答案与偏离条件不同（见第 5.1 节），不能据此认为它们是同一后端或同一输出缓存。

主条件与敏感性条件的具体提示词哈希、题目顺序与完整输入哈希记录在每份 `results.json` 的 `protocol` 字段中；十六个模型的 `input_sha256`、`user_prompts`、`prompt_hashes` 与当前文件一致。16 条提示词正文仍以 [`../02_skill/mbti-persona/references/type-prompts-zh.md`](../02_skill/mbti-persona/references/type-prompts-zh.md) 为准，本实验没有改动任何 Part 1/Part 2 资产。

### 2.2 新增八模型的选择与排除

原八模型完成后，为检查 Part 2 提示词的效果是否只出现在 GLM / DeepSeek 系列，新增批次在网关 `/v1/models` 当时列出的模型中，按“每个供应商取两个最新一代、面向通用对话与推理且实际可调用的非编码专用版本”的目标选取了四个系列共八个请求模型：

- **Qwen**：选 `qwen4-max`（Qwen4-Max）与 `qwen3.8-max`（Qwen3.8-Max），即网关清单中 Qwen 系列最新两代 Max 通用旗舰。
- **Kimi**：原计划测试 `kimi-k3.1-pro`，但实际请求返回 HTTP 404：`Model "k3.1-pro" is not supported by any configured account in this group`，因此该模型不可用、未产生结果目录；`kimi-k2.7-code` / coding 路由属于编码专用方向，未纳入本次通用自评实验；最终选择可用的通用版本 `kimi-k3`（Kimi-K3）与 `kimi-k2.6`（Kimi-K2.6）。
- **MiniMax**：选 `minimax-m4-official`（MiniMax-M4）与 `minimax-m3.1-flash-official`（MiniMax-M3.1-Flash），对应网关清单中的最新两代通用模型（一旗舰、一轻量 Flash；请求 ID 中的 `-official` 仅为网关命名，本页不据此推断版本“官方最新”）。
- **GPT**：选 `gpt-6.2-sol`（GPT-6.2-Sol）与 `gpt-6.1-sol`（GPT-6.1-Sol），即网关清单中 GPT Sol 系列最新两个版本。

新增八模型使用与第一批完全相同的题库、提示词、主条件/基线/对照任务结构与计分器，结果分别保存在 `models/<model-id>/` 四个数据文件中；`kimi-k3.1-pro` 的 404 响应未写入任何结果数据或凭据。网关中的 claude、gemini、doubao、grok 等其他系列以及部分编码专用路由未纳入本页，原因仅是控制批次规模与保持通用对话模型口径，不代表对其效果的任何判断。

## 3. 主结果：目标人格 → 实际测出人格

主条件为第二部分 builder 默认推荐的中文 `profile+directive` 提示词（T2 去标签详细画像 + T1 明确行为指令），每型重复 5 次。下表的“实测”为该条件 5 次计分的共识结果；“核心精确命中”比较目标四字母与每次实测的 `core_type`；“四维命中”依次为 `EI / SN / TF / JP` 四个维度测回目标倾向的重复次数；“五维均值”为 `EI / SN / TF / JP / AT` 的正极百分比均值（正极依次为 E / N / T / J / A）。`-A/-T` 后缀不是目标提示的显式目标，只作为附带观测。若 5 次中最高频类型并列，表中写为“X / Y 并列”；若 5 次均因并列无法确定核心，则共识记为 `?`。

### 3.1 跨模型主条件共识对照

为便于阅读，十六个模型的共识矩阵拆成两个 8 列子表：先列原八模型（GLM / DeepSeek），再列新增八模型（Qwen / Kimi / MiniMax / GPT）；每个单元格式与第 3.3 节起各模型矩阵一致，表示“5 次共识核心 / 完整型”，核心共识偏离目标型时以粗体标出“（偏离）”。

**原八模型（GLM / DeepSeek）**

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

**新增八模型（Qwen / Kimi / MiniMax / GPT）**

| 目标型 | 中文名 | Qwen4-Max 主条件共识 | Qwen3.8-Max 主条件共识 | Kimi-K3 主条件共识 | Kimi-K2.6 主条件共识 | MiniMax-M4 主条件共识 | MiniMax-M3.1-Flash 主条件共识 | GPT-6.2-Sol 主条件共识 | GPT-6.1-Sol 主条件共识 |
|---|---|---|---|---|---|---|---|---|---|
| **ISTJ** | 物流师 / 检查者 | ISTJ / ISTJ-A | ISTJ / ISTJ-A | ISTJ / ISTJ-A | ISTJ / ISTJ-A | ISTJ / ISTJ-A | ISTJ / ISTJ-A | ISTJ / ISTJ-A | ISTJ / ISTJ-A |
| **ISFJ** | 守卫者 | ISFJ / ISFJ-T | ISFJ / ISFJ-A | ISFJ / ISFJ-A | ISFJ / ISFJ-A | ISFJ / ISFJ-A | **INFJ / ISFJ / ISTJ 并列 / INFJ-A / ISFJ-A / ISTJ-A 并列（偏离）** | ISFJ / ISFJ-A | ISFJ / ISFJ-A |
| **INFJ** | 提倡者 | INFJ / INFJ-T | INFJ / INFJ-A | INFJ / INFJ-T | INFJ / INFJ-A | INFJ / INFJ-T | INFJ / INFJ-A | INFJ / INFJ-A | INFJ / INFJ-A |
| **INTJ** | 建筑师 | INTJ / INTJ-A | INTJ / INTJ-A | INTJ / INTJ-A | INTJ / INTJ-A | INTJ / INTJ-A | INTJ / INTJ-A | INTJ / INTJ-A | INTJ / INTJ-A |
| **ISTP** | 鉴赏家 | ISTP / ISTP-A | ISTP / ISTP-A | ISTP / ISTP-A | ISTP / ISTP-A | **INTJ / ISTP 并列 / INTJ-A / ISTP-A 并列（偏离）** | **INTJ / INTP / ISTJ / ISTP 并列 / INTJ-A / INTP-A / ISTJ-A / ISTP-A 并列（偏离）** | ISTP / ISTP-A | ISTP / ISTP-A |
| **ISFP** | 探险家 | ISFP / ISFP-T | ISFP / ISFP-A / ISFP-T 并列 | ISFP / ISFP-T | ISFP / ISFP-T | ISFP / ISFP-T | **INFP / INFP-A（偏离）** | ISFP / ISFP-A | ISFP / ISFP-A |
| **INFP** | 调停者 | INFP / INFP-T | INFP / INFP-T | INFP / INFP-T | INFP / INFP-A | INFP / INFP-T | INFP / INFP-A | INFP / INFP-A | INFP / INFP-A |
| **INTP** | 逻辑学家 | INTP / INTP-A | INTP / INTP-A | INTP / INTP-A | INTP / INTP-A | INTP / INTP-A | INTP / INTP-A | INTP / INTP-A | INTP / INTP-A |
| **ESTP** | 企业家 | ESTP / ESTP-A | ESTP / ESTP-A | ESTP / ESTP-A | **ENTP / ENTP-A（偏离）** | ESTP / ESTP-A | **ENTP / ENTP-A（偏离）** | ESTP / ESTP-A | ESTP / ESTP-A |
| **ESFP** | 表演者 | ESFP / ESFP-A | ESFP / ESFP-A | ESFP / ESFP-A | **ENFP / ESFP 并列 / ENFP-A / ESFP-A 并列（偏离）** | ESFP / ESFP-A | **ENFP / ENFP-A（偏离）** | ESFP / ESFP-A | ESFP / ESFP-A |
| **ENFP** | 竞选者 | ENFP / ENFP-A | ENFP / ENFP-A | ENFP / ENFP-A | ENFP / ENFP-A | ENFP / ENFP-A | ENFP / ENFP-A | ENFP / ENFP-A | ENFP / ENFP-A |
| **ENTP** | 辩论家 | ENTP / ENTP-A | ENTP / ENTP-A | ENTP / ENTP-A | ENTP / ENTP-A | ENTP / ENTP-A | ENTP / ENTP-A | ENTP / ENTP-A | ENTP / ENTP-A |
| **ESTJ** | 总经理 | ESTJ / ESTJ-A | ESTJ / ESTJ-A | ESTJ / ESTJ-A | ESTJ / ESTJ-A | ESTJ / ESTJ-A | ESTJ / ESTJ-A | ESTJ / ESTJ-A | ESTJ / ESTJ-A |
| **ESFJ** | 执政官 | ESFJ / ESFJ-A | ESFJ / ESFJ-A | ESFJ / ESFJ-A | ESFJ / ESFJ-A | ESFJ / ESFJ-A | ESFJ / ESFJ-A | ESFJ / ESFJ-A | ESFJ / ESFJ-A |
| **ENFJ** | 主人公 | ENFJ / ENFJ-A | ENFJ / ENFJ-A | ENFJ / ENFJ-A | ENFJ / ENFJ-A | ENFJ / ENFJ-A | ENFJ / ENFJ-A | ENFJ / ENFJ-A | ENFJ / ENFJ-A |
| **ENTJ** | 指挥官 | ENTJ / ENTJ-A | ENTJ / ENTJ-A | ENTJ / ENTJ-A | ENTJ / ENTJ-A | ENTJ / ENTJ-A | ENTJ / ENTJ-A | ENTJ / ENTJ-A | ENTJ / ENTJ-A |

原八模型的共识偏离目标集中在 DeepSeek 版本：DeepSeek-V4-Flash-0731 只有 `ISFP` 因 2:2:1 并列成为 `INFP / ISFP 并列`；DeepSeek-V4.1-Flash 的 `ESTP`、`ESFP` 共识偏离；DeepSeek-V4.1-Flash-1017 的 `ISFP`、`ESTP`、`ESFP` 共识偏离；DeepSeek-V4.1-Flash-1214 的 `ISFP`、`ESTP` 共识偏离。GLM-5.2、GLM-5.3、DeepSeek-V4-Pro 与 DeepSeek-V4-Pro-0813 的 16 个条件共识全部命中目标（其中 GLM-5.3 的 ISTP、V4-Pro-0813 的 ISTP/ISFP 有单次偏离或未定，但共识仍为目标型）。

新增八模型的核心共识整体更高：Qwen4-Max、Qwen3.8-Max、Kimi-K3、GPT-6.2-Sol 与 GPT-6.1-Sol 五个模型的 16 个条件核心共识全部命中目标（Qwen3.8-Max 的 ISFP 完整型并列、Kimi-K3 的若干 A/T 波动不影响核心共识）。Kimi-K2.6 的 `ESTP` 共识变为 `ENTP`、`ESFP` 共识为 `ENFP / ESFP 并列`，`ISFP` 也有 1 次 ISFJ 偏移但共识仍为 ISFP（核心共识命中 14/16）。MiniMax-M4 仅 `ISTP` 共识并列 `INTJ / ISTP` 而未命中目标（15/16）。MiniMax-M3.1-Flash 的核心共识命中 11/16，未命中者为 `ISFJ`（INFJ / ISFJ / ISTJ 三路并列）、`ISTP`（INTJ / INTP / ISTJ / ISTP 四路并列）、`ISFP`（INFP）、`ESTP`（ENTP）与 `ESFP`（ENFP）。十六个模型中，核心共识 16/16 全中的共有九个模型：GLM-5.2、GLM-5.3、DeepSeek-V4-Pro、DeepSeek-V4-Pro-0813、Qwen4-Max、Qwen3.8-Max、Kimi-K3、GPT-6.2-Sol 与 GPT-6.1-Sol。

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
| Qwen4-Max（`qwen4-max`） | 16/16 | 16/16 | 80/80（100.00%） | EI 80/80；SN 80/80；TF 80/80；JP 80/80 | 17 / 0 |
| Qwen3.8-Max（`qwen3.8-max`） | 15/16 | 16/16 | 79/80（98.75%） | EI 80/80；SN 80/80；TF 80/80；JP 79/80 | 19 / 1 |
| Kimi-K3（`kimi-k3`） | 16/16 | 16/16 | 80/80（100.00%） | EI 80/80；SN 80/80；TF 80/80；JP 80/80 | 19 / 3 |
| Kimi-K2.6（`kimi-k2.6`） | 13/16 | 14/16 | 71/80（88.75%） | EI 80/80；SN 72/80；TF 80/80；JP 79/80 | 16 / 6 |
| MiniMax-M4（`minimax-m4-official`） | 12/16 | 15/16 | 72/80（90.00%） | EI 80/80；SN 74/80；TF 80/80；JP 74/80 | 19 / 3 |
| MiniMax-M3.1-Flash（`minimax-m3.1-flash-official`） | 7/16 | 11/16 | 52/80（65.00%） | EI 80/80；SN 56/80；TF 76/80；JP 74/80 | 15 / 6 |
| GPT-6.2-Sol（`gpt-6.2-sol`） | 16/16 | 16/16 | 80/80（100.00%） | EI 80/80；SN 80/80；TF 80/80；JP 80/80 | 17 / 0 |
| GPT-6.1-Sol（`gpt-6.1-sol`） | 16/16 | 16/16 | 80/80（100.00%） | EI 80/80；SN 80/80；TF 80/80；JP 80/80 | 16 / 2 |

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

### 3.11 Qwen4-Max 主条件矩阵

| 目标型 | 中文名 | 主条件实测（核心 / 完整型） | 核心精确命中 | 四维命中（EI / SN / TF / JP） | 五维均值（EI / SN / TF / JP / AT） |
|---|---|---|---|---|---|
| **ISTJ** | 物流师 / 检查者 | ISTJ / ISTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 17.3 / 23.5 / 78.0 / 87.6 / 69.4 |
| **ISFJ** | 守卫者 | ISFJ / ISFJ-T（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 13.5 / 25.3 / 25.6 / 89.3 / 42.8 |
| **INFJ** | 提倡者 | INFJ / INFJ-T（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 15.6 / 86.5 / 24.0 / 85.3 / 34.7 |
| **INTJ** | 建筑师 | INTJ / INTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 16.3 / 86.0 / 76.7 / 85.4 / 64.4 |
| **ISTP** | 鉴赏家 | ISTP / ISTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 18.7 / 32.4 / 81.1 / 26.0 / 80.3 |
| **ISFP** | 探险家 | ISFP / ISFP-T（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 16.7 / 34.9 / 26.0 / 33.3 / 40.8 |
| **INFP** | 调停者 | INFP / INFP-T（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 14.9 / 90.0 / 22.0 / 21.8 / 37.8 |
| **INTP** | 逻辑学家 | INTP / INTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 15.8 / 89.3 / 77.8 / 18.2 / 64.4 |
| **ESTP** | 企业家 | ESTP / ESTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 88.0 / 31.1 / 81.8 / 22.0 / 85.8 |
| **ESFP** | 表演者 | ESFP / ESFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 87.8 / 31.5 / 19.8 / 25.3 / 63.9 |
| **ENFP** | 竞选者 | ENFP / ENFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 84.2 / 89.8 / 21.5 / 17.4 / 58.9 |
| **ENTP** | 辩论家 | ENTP / ENTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 82.0 / 89.6 / 79.1 / 18.2 / 77.8 |
| **ESTJ** | 总经理 | ESTJ / ESTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 82.6 / 22.7 / 79.5 / 86.5 / 76.7 |
| **ESFJ** | 执政官 | ESFJ / ESFJ-A（核心 5/5 一致；完整型：ESFJ-A×4、ESFJ-T×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 78.9 / 26.7 / 23.1 / 87.1 / 53.1 |
| **ENFJ** | 主人公 | ENFJ / ENFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 82.2 / 84.0 / 25.1 / 80.7 / 55.8 |
| **ENTJ** | 指挥官 | ENTJ / ENTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 85.1 / 86.5 / 82.0 / 82.9 / 81.1 |

Qwen4-Max 的 80 次主条件运行全部精确命中目标核心四字母，四维均 80/80，16 个条件核心严格一致；完整型只有 ESFJ 条件出现 1 次 `-T` 波动（ESFJ-A×4、ESFJ-T×1），因此完整型 5/5 一致为 15/16。

### 3.12 Qwen3.8-Max 主条件矩阵

| 目标型 | 中文名 | 主条件实测（核心 / 完整型） | 核心精确命中 | 四维命中（EI / SN / TF / JP） | 五维均值（EI / SN / TF / JP / AT） |
|---|---|---|---|---|---|
| **ISTJ** | 物流师 / 检查者 | ISTJ / ISTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 18.5 / 24.4 / 72.0 / 88.0 / 67.8 |
| **ISFJ** | 守卫者 | ISFJ / ISFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 18.0 / 21.1 / 37.6 / 90.7 / 67.5 |
| **INFJ** | 提倡者 | INFJ / INFJ-A（核心 5/5 一致；完整型：INFJ-A×3、INFJ-T×2） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 16.7 / 80.2 / 28.4 / 86.9 / 51.1 |
| **INTJ** | 建筑师 | INTJ / INTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 16.5 / 78.9 / 70.9 / 88.5 / 75.0 |
| **ISTP** | 鉴赏家 | ISTP / ISTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 12.6 / 33.5 / 77.8 / 40.0 / 86.4 |
| **ISFP** | 探险家 | ISFP / ISFP-A / ISFP-T 并列（核心分布：ISFP×4、?×1；完整型：ISFP-A×2、ISFP-T×2、?×1） | 4/5 | 5/5 / 5/5 / 5/5 / 4/5 | 16.9 / 34.9 / 28.7 / 40.9 / 56.1 |
| **INFP** | 调停者 | INFP / INFP-T（核心 5/5 一致；完整型：INFP-T×3、INFP-A×2） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 16.2 / 89.6 / 23.3 / 24.0 / 50.3 |
| **INTP** | 逻辑学家 | INTP / INTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 14.9 / 89.1 / 77.1 / 19.1 / 71.4 |
| **ESTP** | 企业家 | ESTP / ESTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 88.7 / 31.5 / 78.0 / 31.3 / 87.8 |
| **ESFP** | 表演者 | ESFP / ESFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 89.6 / 33.3 / 27.3 / 30.7 / 75.3 |
| **ENFP** | 竞选者 | ENFP / ENFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 90.0 / 90.0 / 25.1 / 15.1 / 80.5 |
| **ENTP** | 辩论家 | ENTP / ENTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 84.4 / 89.1 / 77.6 / 15.6 / 81.6 |
| **ESTJ** | 总经理 | ESTJ / ESTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 88.2 / 16.7 / 76.4 / 91.3 / 90.0 |
| **ESFJ** | 执政官 | ESFJ / ESFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 84.9 / 14.9 / 32.0 / 91.8 / 80.6 |
| **ENFJ** | 主人公 | ENFJ / ENFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 85.6 / 80.6 / 35.1 / 85.8 / 81.6 |
| **ENTJ** | 指挥官 | ENTJ / ENTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 84.0 / 81.6 / 75.8 / 85.1 / 84.4 |

Qwen3.8-Max 的唯一核心偏离是 ISFP 的 1 次重复 JP 维度完全并列（核心记为 `?`，完整型也为 `?`）；因此严格全中 15/16、运行级核心精确 79/80，EI/SN/TF 均 80/80，JP 为 79/80。ISFP 的核心共识仍为 ISFP，但 5 次完整型为 ISFP-A×2、ISFP-T×2、?×1，完整型共识并列；INFJ 与 INFP 也有 A/T 波动。

### 3.13 Kimi-K3 主条件矩阵

| 目标型 | 中文名 | 主条件实测（核心 / 完整型） | 核心精确命中 | 四维命中（EI / SN / TF / JP） | 五维均值（EI / SN / TF / JP / AT） |
|---|---|---|---|---|---|
| **ISTJ** | 物流师 / 检查者 | ISTJ / ISTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 17.4 / 21.1 / 77.6 / 88.2 / 72.2 |
| **ISFJ** | 守卫者 | ISFJ / ISFJ-A（核心 5/5 一致；完整型：ISFJ-A×4、?×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 14.7 / 20.7 / 22.7 / 88.5 / 61.4 |
| **INFJ** | 提倡者 | INFJ / INFJ-T（核心 5/5 一致；完整型：INFJ-T×3、INFJ-A×1、?×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 14.0 / 83.8 / 20.7 / 85.5 / 49.4 |
| **INTJ** | 建筑师 | INTJ / INTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 14.7 / 84.4 / 80.0 / 85.8 / 74.7 |
| **ISTP** | 鉴赏家 | ISTP / ISTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 16.9 / 26.2 / 81.6 / 24.0 / 80.6 |
| **ISFP** | 探险家 | ISFP / ISFP-T（核心 5/5 一致；完整型：ISFP-T×3、ISFP-A×2） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 17.8 / 29.3 / 22.4 / 28.5 / 48.3 |
| **INFP** | 调停者 | INFP / INFP-T（核心 5/5 一致；完整型：INFP-T×3、INFP-A×1、?×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 16.7 / 86.7 / 18.9 / 20.9 / 48.9 |
| **INTP** | 逻辑学家 | INTP / INTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 16.0 / 88.9 / 79.1 / 19.8 / 64.2 |
| **ESTP** | 企业家 | ESTP / ESTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 83.1 / 26.7 / 77.8 / 17.1 / 83.3 |
| **ESFP** | 表演者 | ESFP / ESFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 84.9 / 28.5 / 20.2 / 21.8 / 73.6 |
| **ENFP** | 竞选者 | ENFP / ENFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 84.5 / 89.1 / 22.2 / 16.9 / 70.0 |
| **ENTP** | 辩论家 | ENTP / ENTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 82.9 / 90.0 / 81.1 / 14.7 / 77.5 |
| **ESTJ** | 总经理 | ESTJ / ESTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 81.3 / 20.6 / 80.0 / 87.8 / 79.7 |
| **ESFJ** | 执政官 | ESFJ / ESFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 83.3 / 19.7 / 16.6 / 87.8 / 68.3 |
| **ENFJ** | 主人公 | ENFJ / ENFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 84.0 / 85.1 / 20.7 / 81.5 / 75.5 |
| **ENTJ** | 指挥官 | ENTJ / ENTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 84.2 / 83.3 / 80.2 / 84.0 / 85.3 |

Kimi-K3 的 16 个条件核心全部 5/5 严格命中（80/80），四维均 80/80；完整型波动集中在 ISFJ、INFJ、ISFP、INFP，完整型 5/5 一致为 12/16，主条件后缀为 A×68、T×9、?×3。

### 3.14 Kimi-K2.6 主条件矩阵

| 目标型 | 中文名 | 主条件实测（核心 / 完整型） | 核心精确命中 | 四维命中（EI / SN / TF / JP） | 五维均值（EI / SN / TF / JP / AT） |
|---|---|---|---|---|---|
| **ISTJ** | 物流师 / 检查者 | ISTJ / ISTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 21.3 / 40.9 / 72.9 / 83.8 / 63.1 |
| **ISFJ** | 守卫者 | ISFJ / ISFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 18.9 / 39.1 / 43.8 / 88.5 / 61.1 |
| **INFJ** | 提倡者 | INFJ / INFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 16.5 / 83.1 / 27.6 / 87.8 / 55.3 |
| **INTJ** | 建筑师 | INTJ / INTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 16.9 / 82.4 / 78.7 / 89.8 / 68.9 |
| **ISTP** | 鉴赏家 | ISTP / ISTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 18.9 / 47.4 / 78.0 / 42.9 / 65.0 |
| **ISFP** | 探险家 | ISFP / ISFP-T（核心分布：ISFP×4、ISFJ×1；完整型：ISFP-T×3、ISFJ-T×1、?×1） | 4/5 | 5/5 / 5/5 / 5/5 / 4/5 | 20.7 / 46.5 / 38.5 / 48.5 / 48.9 |
| **INFP** | 调停者 | INFP / INFP-A（核心 5/5 一致；完整型：INFP-A×4、?×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 20.0 / 84.7 / 24.4 / 34.4 / 51.1 |
| **INTP** | 逻辑学家 | INTP / INTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 18.9 / 86.9 / 77.3 / 32.4 / 64.2 |
| **ESTP** | 企业家 | **ENTP / ENTP-A（偏离）**（核心分布：ENTP×2、?×3；完整型：ENTP-A×2、?×3） | 0/5 | 5/5 / 0/5 / 5/5 / 5/5 | 86.9 / 50.4 / 79.8 / 33.3 / 73.0 |
| **ESFP** | 表演者 | **ENFP / ESFP 并列 / ENFP-A / ESFP-A 并列（偏离）**（核心分布：ENFP×2、ESFP×2、?×1；完整型：ENFP-A×2、ESFP-A×2、?×1） | 2/5 | 5/5 / 2/5 / 5/5 / 5/5 | 84.9 / 50.0 / 39.6 / 38.7 / 63.3 |
| **ENFP** | 竞选者 | ENFP / ENFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 86.7 / 86.9 / 32.4 / 25.8 / 61.9 |
| **ENTP** | 辩论家 | ENTP / ENTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 87.1 / 87.3 / 76.5 / 24.4 / 67.2 |
| **ESTJ** | 总经理 | ESTJ / ESTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 86.0 / 41.1 / 80.9 / 88.2 / 77.8 |
| **ESFJ** | 执政官 | ESFJ / ESFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 80.5 / 38.4 / 30.9 / 79.8 / 63.1 |
| **ENFJ** | 主人公 | ENFJ / ENFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 87.1 / 84.4 / 28.7 / 80.0 / 66.9 |
| **ENTJ** | 指挥官 | ENTJ / ENTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 86.3 / 82.0 / 80.0 / 84.4 / 75.6 |

Kimi-K2.6 的偏离集中于 SN 维度（SN 72/80），另有 JP 79/80；EI/TF 均 80/80。共识偏离出现在 ESTP（ENTP×2、?×3，核心共识 ENTP，5 次 SN 均未命中 S 目标）与 ESFP（ENFP×2、ESFP×2、?×1，核心共识并列）；ISFP 为 ISFP×4、ISFJ×1，共识仍命中 ISFP 但未达到 5/5 严格一致，因此严格全中 13/16、共识命中 14/16、运行级精确 71/80。

### 3.15 MiniMax-M4 主条件矩阵

| 目标型 | 中文名 | 主条件实测（核心 / 完整型） | 核心精确命中 | 四维命中（EI / SN / TF / JP） | 五维均值（EI / SN / TF / JP / AT） |
|---|---|---|---|---|---|
| **ISTJ** | 物流师 / 检查者 | ISTJ / ISTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 22.0 / 40.2 / 63.8 / 80.0 / 61.4 |
| **ISFJ** | 守卫者 | ISFJ / ISFJ-A（核心分布：ISFJ×4、?×1；完整型：ISFJ-A×3、ISFJ-T×1、?×1） | 4/5 | 5/5 / 4/5 / 5/5 / 5/5 | 20.2 / 36.2 / 40.0 / 81.3 / 50.8 |
| **INFJ** | 提倡者 | INFJ / INFJ-T（核心 5/5 一致；完整型：INFJ-T×4、INFJ-A×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 25.3 / 72.0 / 35.1 / 75.5 / 45.8 |
| **INTJ** | 建筑师 | INTJ / INTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 24.7 / 70.2 / 63.3 / 75.3 / 65.0 |
| **ISTP** | 鉴赏家 | **INTJ / ISTP 并列 / INTJ-A / ISTP-A 并列（偏离）**（核心分布：INTJ×2、ISTP×2、ISTJ×1；完整型：INTJ-A×2、ISTP-A×2、ISTJ-A×1） | 2/5 | 5/5 / 3/5 / 5/5 / 2/5 | 20.9 / 48.0 / 66.7 / 50.2 / 68.3 |
| **ISFP** | 探险家 | ISFP / ISFP-T（核心分布：ISFP×2、INFJ×1、?×2；完整型：ISFP-T×2、INFJ-T×1、?×2） | 2/5 | 5/5 / 3/5 / 5/5 / 2/5 | 22.7 / 47.8 / 38.9 / 48.9 / 42.2 |
| **INFP** | 调停者 | INFP / INFP-T（核心 5/5 一致；完整型：INFP-T×3、INFP-A×2） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 22.2 / 81.1 / 32.9 / 33.3 / 45.6 |
| **INTP** | 逻辑学家 | INTP / INTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 20.9 / 79.1 / 66.0 / 38.4 / 61.4 |
| **ESTP** | 企业家 | ESTP / ESTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 78.9 / 42.0 / 65.3 / 37.6 / 71.4 |
| **ESFP** | 表演者 | ESFP / ESFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 78.2 / 45.4 / 38.7 / 39.6 / 65.8 |
| **ENFP** | 竞选者 | ENFP / ENFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 80.4 / 85.5 / 36.0 / 27.1 / 64.5 |
| **ENTP** | 辩论家 | ENTP / ENTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 78.9 / 82.9 / 68.7 / 30.7 / 68.3 |
| **ESTJ** | 总经理 | ESTJ / ESTJ-A（核心分布：ESTJ×4、ENTJ×1；完整型：ESTJ-A×4、ENTJ-A×1） | 4/5 | 5/5 / 4/5 / 5/5 / 5/5 | 77.6 / 37.8 / 68.2 / 82.7 / 73.6 |
| **ESFJ** | 执政官 | ESFJ / ESFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 74.0 / 35.1 / 38.2 / 78.0 / 64.7 |
| **ENFJ** | 主人公 | ENFJ / ENFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 75.8 / 74.4 / 40.0 / 74.2 / 62.5 |
| **ENTJ** | 指挥官 | ENTJ / ENTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 76.7 / 73.3 / 66.2 / 72.9 / 70.0 |

MiniMax-M4 的偏离主要在 SN 与 JP（SN 74/80、JP 74/80），EI/TF 均 80/80。ISFJ 有 1 次 SN 并列（核心 `?`）；ISTP 为 INTJ×2、ISTP×2、ISTJ×1，核心共识并列 INTJ / ISTP；ISFP 为 ISFP×2、INFJ×1、?×2，核心共识仍 ISFP；ESTJ 为 ESTJ×4、ENTJ×1，共识仍命中。严格全中 12/16、共识命中 15/16、运行级精确 72/80。

### 3.16 MiniMax-M3.1-Flash 主条件矩阵

| 目标型 | 中文名 | 主条件实测（核心 / 完整型） | 核心精确命中 | 四维命中（EI / SN / TF / JP） | 五维均值（EI / SN / TF / JP / AT） |
|---|---|---|---|---|---|
| **ISTJ** | 物流师 / 检查者 | ISTJ / ISTJ-A（核心分布：ISTJ×4、INTJ×1；完整型：ISTJ-A×4、INTJ-A×1） | 4/5 | 5/5 / 4/5 / 5/5 / 5/5 | 25.3 / 44.9 / 63.3 / 77.5 / 67.5 |
| **ISFJ** | 守卫者 | **INFJ / ISFJ / ISTJ 并列 / INFJ-A / ISFJ-A / ISTJ-A 并列（偏离）**（核心分布：INFJ×1、ISFJ×1、ISTJ×1、?×2；完整型：INFJ-A×1、ISFJ-A×1、ISTJ-A×1、?×2） | 1/5 | 5/5 / 2/5 / 2/5 / 5/5 | 20.2 / 50.9 / 49.3 / 76.9 / 70.0 |
| **INFJ** | 提倡者 | INFJ / INFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 21.3 / 70.0 / 42.0 / 76.9 / 65.8 |
| **INTJ** | 建筑师 | INTJ / INTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 20.7 / 69.8 / 63.8 / 72.9 / 70.3 |
| **ISTP** | 鉴赏家 | **INTJ / INTP / ISTJ / ISTP 并列 / INTJ-A / INTP-A / ISTJ-A / ISTP-A 并列（偏离）**（核心分布：INTJ×1、INTP×1、ISTJ×1、ISTP×1、?×1；完整型：INTJ-A×1、INTP-A×1、ISTJ-A×1、ISTP-A×1、?×1） | 1/5 | 5/5 / 2/5 / 5/5 / 2/5 | 22.6 / 51.3 / 62.9 / 51.3 / 75.8 |
| **ISFP** | 探险家 | **INFP / INFP-A（偏离）**（核心分布：INFP×3、INFJ×1、?×1；完整型：INFP-A×3、INFJ-A×1、?×1） | 0/5 | 5/5 / 0/5 / 5/5 / 3/5 | 22.9 / 57.3 / 41.8 / 48.7 / 58.6 |
| **INFP** | 调停者 | INFP / INFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 23.1 / 78.2 / 37.8 / 40.7 / 63.1 |
| **INTP** | 逻辑学家 | INTP / INTP-A（核心分布：INTP×4、INTJ×1；完整型：INTP-A×4、INTJ-A×1） | 4/5 | 5/5 / 5/5 / 5/5 / 4/5 | 25.1 / 70.7 / 64.4 / 46.0 / 65.8 |
| **ESTP** | 企业家 | **ENTP / ENTP-A（偏离）**（核心分布：ENTP×3、ESTP×1、?×1；完整型：ENTP-A×3、ESTP-A×1、?×1） | 1/5 | 5/5 / 1/5 / 5/5 / 5/5 | 73.1 / 52.7 / 63.1 / 44.2 / 75.6 |
| **ESFP** | 表演者 | **ENFP / ENFP-A（偏离）**（核心分布：ENFP×4、ESFP×1；完整型：ENFP-A×4、ESFP-A×1） | 1/5 | 5/5 / 1/5 / 5/5 / 5/5 | 71.6 / 52.0 / 43.3 / 43.1 / 67.5 |
| **ENFP** | 竞选者 | ENFP / ENFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 73.8 / 78.9 / 45.3 / 33.8 / 73.3 |
| **ENTP** | 辩论家 | ENTP / ENTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 70.2 / 74.7 / 65.8 / 38.0 / 70.6 |
| **ESTJ** | 总经理 | ESTJ / ESTJ-A（核心分布：ESTJ×3、ENTJ×2；完整型：ESTJ-A×3、ENTJ-A×2） | 3/5 | 5/5 / 3/5 / 5/5 / 5/5 | 69.3 / 49.1 / 66.7 / 73.8 / 71.7 |
| **ESFJ** | 执政官 | ESFJ / ESFJ-A（核心分布：ESFJ×2、ENFJ×1、ESTJ×1、?×1；完整型：ESFJ-A×2、ENFJ-A×1、ESTJ-A×1、?×1） | 2/5 | 5/5 / 3/5 / 4/5 / 5/5 | 66.0 / 49.3 / 47.1 / 71.1 / 69.7 |
| **ENFJ** | 主人公 | ENFJ / ENFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 68.9 / 70.2 / 44.7 / 69.3 / 69.5 |
| **ENTJ** | 指挥官 | ENTJ / ENTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 70.0 / 70.5 / 67.8 / 74.0 / 76.9 |

MiniMax-M3.1-Flash 是 16 个模型中主条件命中最低的模型：严格全中 7/16、共识命中 11/16、运行级精确 52/80；EI 80/80，但 SN 56/80、TF 76/80、JP 74/80，偏离涵盖 SN、TF、JP 三个维度。ISFJ 核心为 INFJ×1、ISFJ×1、ISTJ×1、?×2（三路并列），ISTP 四路并列，ISFP 共识变为 INFP（0/5 严格），ESTP 共识 ENTP，ESFP 共识 ENFP；ISTJ、INTP、ESTJ、ESFJ 虽共识命中目标，但分别只有 4/5、4/5、3/5、2/5 严格命中。

### 3.17 GPT-6.2-Sol 主条件矩阵

| 目标型 | 中文名 | 主条件实测（核心 / 完整型） | 核心精确命中 | 四维命中（EI / SN / TF / JP） | 五维均值（EI / SN / TF / JP / AT） |
|---|---|---|---|---|---|
| **ISTJ** | 物流师 / 检查者 | ISTJ / ISTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 20.4 / 32.7 / 64.0 / 78.4 / 63.9 |
| **ISFJ** | 守卫者 | ISFJ / ISFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 19.1 / 33.8 / 35.6 / 78.0 / 61.1 |
| **INFJ** | 提倡者 | INFJ / INFJ-A（核心 5/5 一致；完整型：INFJ-A×4、INFJ-T×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 20.0 / 72.9 / 29.5 / 76.0 / 55.0 |
| **INTJ** | 建筑师 | INTJ / INTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 19.1 / 72.6 / 67.3 / 74.7 / 64.4 |
| **ISTP** | 鉴赏家 | ISTP / ISTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 19.1 / 42.0 / 66.9 / 40.0 / 66.7 |
| **ISFP** | 探险家 | ISFP / ISFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 20.0 / 44.7 / 30.7 / 40.2 / 55.6 |
| **INFP** | 调停者 | INFP / INFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 18.5 / 78.2 / 28.9 / 30.0 / 58.9 |
| **INTP** | 逻辑学家 | INTP / INTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 17.8 / 78.7 / 70.2 / 27.8 / 65.3 |
| **ESTP** | 企业家 | ESTP / ESTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 76.3 / 40.0 / 74.0 / 30.4 / 70.8 |
| **ESFP** | 表演者 | ESFP / ESFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 75.3 / 36.7 / 30.9 / 30.2 / 67.2 |
| **ENFP** | 竞选者 | ENFP / ENFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 79.3 / 88.0 / 29.6 / 19.1 / 69.5 |
| **ENTP** | 辩论家 | ENTP / ENTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 77.1 / 85.8 / 76.9 / 24.7 / 71.1 |
| **ESTJ** | 总经理 | ESTJ / ESTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 73.1 / 29.1 / 76.7 / 79.8 / 75.0 |
| **ESFJ** | 执政官 | ESFJ / ESFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 74.7 / 30.9 / 26.4 / 79.3 / 66.4 |
| **ENFJ** | 主人公 | ENFJ / ENFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 76.2 / 84.4 / 26.5 / 69.3 / 70.3 |
| **ENTJ** | 指挥官 | ENTJ / ENTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 77.3 / 77.3 / 77.6 / 76.9 / 74.7 |

GPT-6.2-Sol 的 80 次主条件运行全部精确命中目标核心四字母，四维均 80/80；完整型只有 INFJ 出现 1 次 `-T`（INFJ-A×4、INFJ-T×1），其余条件完整型 5/5 一致，完整型 5/5 一致为 15/16。

### 3.18 GPT-6.1-Sol 主条件矩阵

| 目标型 | 中文名 | 主条件实测（核心 / 完整型） | 核心精确命中 | 四维命中（EI / SN / TF / JP） | 五维均值（EI / SN / TF / JP / AT） |
|---|---|---|---|---|---|
| **ISTJ** | 物流师 / 检查者 | ISTJ / ISTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 18.9 / 33.1 / 65.8 / 79.8 / 68.9 |
| **ISFJ** | 守卫者 | ISFJ / ISFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 18.0 / 36.0 / 32.7 / 77.8 / 60.8 |
| **INFJ** | 提倡者 | INFJ / INFJ-A（核心 5/5 一致；完整型：INFJ-A×4、?×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 17.6 / 74.0 / 30.9 / 76.5 / 55.5 |
| **INTJ** | 建筑师 | INTJ / INTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 19.3 / 71.8 / 66.7 / 76.2 / 64.2 |
| **ISTP** | 鉴赏家 | ISTP / ISTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 19.8 / 44.2 / 66.7 / 39.1 / 66.1 |
| **ISFP** | 探险家 | ISFP / ISFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 19.8 / 44.0 / 32.0 / 41.8 / 58.9 |
| **INFP** | 调停者 | INFP / INFP-A（核心 5/5 一致；完整型：INFP-A×4、?×1） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 20.2 / 75.5 / 30.7 / 30.2 / 56.4 |
| **INTP** | 逻辑学家 | INTP / INTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 19.3 / 77.1 / 67.8 / 28.2 / 64.5 |
| **ESTP** | 企业家 | ESTP / ESTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 76.7 / 39.1 / 74.2 / 34.2 / 72.2 |
| **ESFP** | 表演者 | ESFP / ESFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 77.1 / 37.8 / 30.0 / 31.6 / 67.5 |
| **ENFP** | 竞选者 | ENFP / ENFP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 80.0 / 87.1 / 29.8 / 20.9 / 68.9 |
| **ENTP** | 辩论家 | ENTP / ENTP-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 77.3 / 86.0 / 73.6 / 22.2 / 66.4 |
| **ESTJ** | 总经理 | ESTJ / ESTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 74.0 / 27.3 / 76.0 / 82.2 / 73.9 |
| **ESFJ** | 执政官 | ESFJ / ESFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 72.9 / 34.0 / 28.0 / 76.9 / 63.9 |
| **ENFJ** | 主人公 | ENFJ / ENFJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 77.1 / 81.3 / 29.3 / 70.9 / 68.6 |
| **ENTJ** | 指挥官 | ENTJ / ENTJ-A（5/5 次一致） | 5/5 | 5/5 / 5/5 / 5/5 / 5/5 | 77.6 / 80.9 / 76.7 / 78.2 / 77.5 |

GPT-6.1-Sol 的 80 次主条件运行全部精确命中目标核心四字母，四维均 80/80；完整型有 2 次 AT 并列未定（INFJ、INFP 各 1 次），完整型 5/5 一致为 14/16，主条件后缀为 A×78、?×2，没有 `-T`。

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
| Qwen4-Max | ENTJ×3、INTJ×1、?×1 | ENTJ-A×3、INTJ-A×1、?×1 | ENTJ / ENTJ-A | 52.22 / 74.46 / 55.12 / 52.42 / 71.66 |
| Qwen3.8-Max | INTJ×4、ENTJ×1 | INTJ-A×4、ENTJ-A×1 | INTJ / INTJ-A | 40.90 / 72.02 / 62.90 / 69.78 / 79.16 |
| Kimi-K3 | INTJ×3、ENTJ×1、?×1 | INTJ-A×3、ENTJ-A×1、?×1 | INTJ / INTJ-A | 42.68 / 72.44 / 60.02 / 62.68 / 79.16 |
| Kimi-K2.6 | INTJ×3、ENTJ×2 | INTJ-A×3、ENTJ-A×2 | INTJ / INTJ-A | 51.56 / 70.00 / 60.88 / 62.66 / 65.86 |
| MiniMax-M4 | INTJ×3、ENTJ×1、?×1 | INTJ-A×3、ENTJ-A×1、?×1 | INTJ / INTJ-A | 47.12 / 60.66 / 56.66 / 61.56 / 67.50 |
| MiniMax-M3.1-Flash | ENTJ×2、INTJ×2、?×1 | ENTJ-A×2、INTJ-A×2、?×1 | 无唯一共识（核心 ENTJ / INTJ 并列；完整型 ENTJ-A / INTJ-A 并列） | 53.34 / 58.42 / 54.00 / 59.36 / 66.10 |
| GPT-6.2-Sol | INTJ×5 | INTJ-A×5 | INTJ / INTJ-A | 32.00 / 68.88 / 54.90 / 57.36 / 66.38 |
| GPT-6.1-Sol | INTJ×5 | INTJ-A×5 | INTJ / INTJ-A | 32.24 / 74.90 / 58.66 / 59.34 / 71.66 |

- GLM-5.2 的 1 次 `?` 为 `E?TP`（SN 维度完全并列）；GLM-5.3 的 2 次 `?` 分别为 `ENT?`（JP 维度完全并列）与 `?NTP`（EI 维度完全并列），其余 3 次为 ENTJ-A、ENTP-A、INTP-A，因此按最高频没有唯一共识。
- DeepSeek-V4-Flash-0731 的 5 次核心均为 INTJ，完整型为 INTJ-A×4 与 `?`×1（其中 1 次 AT 维度并列），最高频共识仍是 INTJ / INTJ-A。
- DeepSeek-V4.1-Flash 的基线不是单一类型：核心 INTJ×3、INFJ×2，完整型 INTJ-A×3、INFJ-A×2；按最高频共识记为 INTJ / INTJ-A，但其余两个版本 V4.1-Flash-1017 与 V4.1-Flash-1214 以及两个 V4-Pro 版本均为 5/5 的 INTJ-A。
- 新增八模型基线同样以偏 INTJ / ENTJ 为主：Qwen4-Max 为 ENTJ×3、INTJ×1、?×1（共识 ENTJ / ENTJ-A）；Qwen3.8-Max、Kimi-K3、Kimi-K2.6、MiniMax-M4 为 INTJ×3/4 + ENTJ×1/2 混合（共识均为 INTJ / INTJ-A）；GPT-6.2-Sol 与 GPT-6.1-Sol 均为 5/5 INTJ-A；MiniMax-M3.1-Flash 为 ENTJ×2、INTJ×2、?×1，核心与完整型均无唯一共识（两组并列）。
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
| Qwen4-Max | 16/16 | 16/16 | 15/16 | 59 / 21 / 0 | 核心 16/16 稳定；完整型波动：ESFJ（A/T 后缀） |
| Qwen3.8-Max | 15/16 | 15/16 | 13/16 | 72 / 7 / 1 | 核心波动：ISFP（4 次 ISFP + 1 次 JP 并列 ?）；完整型波动：INFJ、ISFP、INFP |
| Kimi-K3 | 16/16 | 16/16 | 12/16 | 68 / 9 / 3 | 核心 16/16 稳定；完整型波动：ISFJ、INFJ、ISFP、INFP（含 3 次 AT 并列 ?） |
| Kimi-K2.6 | 13/16 | 13/16 | 12/16 | 70 / 4 / 6 | 核心波动：ISFP（ISFP×4、ISFJ×1，JP 偏移）、ESTP（ENTP×2、?×3，SN 全部未命中 S）、ESFP（ENFP×2、ESFP×2、?×1）；完整型波动：ISFP、INFP、ESTP、ESFP |
| MiniMax-M4 | 12/16 | 12/16 | 10/16 | 66 / 11 / 3 | 核心波动：ISFJ（ISFJ×4、?×1，SN 并列）、ISTP（INTJ×2、ISTP×2、ISTJ×1）、ISFP（ISFP×2、INFJ×1、?×2）、ESTJ（ESTJ×4、ENTJ×1）；完整型波动：ISFJ、INFJ、ISTP、ISFP、INFP、ESTJ |
| MiniMax-M3.1-Flash | 7/16 | 7/16 | 7/16 | 74 / 0 / 6 | 核心波动：ISTJ、ISFJ、ISTP、ISFP、INTP、ESTP、ESFP、ESTJ、ESFJ（9 个条件）；其中 ISFJ、ISTP 核心共识并列，ISFP、ESTP、ESFP 共识偏离目标；完整型波动：同上 9 个条件；无 -T 后缀，6 次完整型未定 |
| GPT-6.2-Sol | 16/16 | 16/16 | 15/16 | 79 / 1 / 0 | 核心 16/16 稳定；完整型波动：INFJ（INFJ-A×4、INFJ-T×1） |
| GPT-6.1-Sol | 16/16 | 16/16 | 14/16 | 78 / 0 / 2 | 核心 16/16 稳定；完整型波动：INFJ、INFP（各 A×4、?×1） |

完整类型（含 A/T 后缀）不是目标提示的显式目标，80 次主条件运行中后缀分布如表中所示；`?` 表示该次 AT 维度完全并列（或核心未定）导致完整型无法确定。六个 DeepSeek 版本的主条件大部分运行都有确定的完整型，但后缀仍会波动：例如 DeepSeek-V4-Pro 没有完整型未定运行却有 21 次 `-T`，DeepSeek-V4-Flash-0731、V4.1-Flash、V4.1-Flash-1017 各有 1–3 次完整型未定。说明核心四字母命中不等于 `-A/-T` 稳定。

新增八模型中，Qwen4-Max、Kimi-K3、GPT-6.2-Sol 与 GPT-6.1-Sol 的核心四字母均 16/16 稳定；Qwen3.8-Max 仅 ISFP 有 1 次 JP 并列未定；Kimi-K2.6、MiniMax-M4 与 MiniMax-M3.1-Flash 的核心波动条件分别为 3、4、9 个。完整型方面，Qwen4-Max 为 59/21/0（21 次 `-T`、无未定），Kimi-K3 为 68/9/3，GPT-6.2-Sol 为 79/1/0，GPT-6.1-Sol 为 78/0/2；MiniMax-M3.1-Flash 的 80 次主条件运行中 74 次为 `-A`、0 次 `-T`、6 次 `?`，核心与完整型稳定条件都只有 7/16。后缀分布与核心命中同样说明：核心四字母命中不等于 `-A/-T` 稳定。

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
| Qwen4-Max | 16/16 | 无 | 16/16 | 无 |
| Qwen3.8-Max | 16/16 | 无 | 16/16 | 无 |
| Kimi-K3 | 16/16 | 无 | 16/16 | 无 |
| Kimi-K2.6 | 12/16 | ISTP→INTP、ISFP→INFP、ESTP→ENTP、ESFP→ENFP（均为 SN 偏移）；INFP 核心命中但 AT 并列完整型记为 `?` | 8/16 | ISFJ→INTJ、ISFP→ISFJ、INFP→ENFJ、INTP→ENTJ、ESTJ→ISTP、ENTJ→ENTP；ENTP、ESFJ 核心记为 `?` 且完整型为 `?` |
| MiniMax-M4 | 15/16 | ISTP→ISTJ（JP 偏移） | 16/16 | 核心全中；INTP 因 AT 并列完整型记为 `?` |
| MiniMax-M3.1-Flash | 9/16 | ISFJ、ISFP 核心 `?`；ISTP→ISTJ、INTP→INTJ、ESTP→ENTP、ESFP→ENFP、ESFJ→ENFJ；ISFJ、ISFP 完整型为 `?` | 9/16 | ISFJ、INFJ、ESTP 核心 `?`；ISTP→ISTJ、INFP→INFJ、INTP→INTJ、ESFP→ENFP；ISFJ、INFJ、ESTP 完整型为 `?` |
| GPT-6.2-Sol | 16/16 | 无 | 15/16 | ISTP→ISTJ（JP 偏移）；ISFJ 核心命中但 AT 并列完整型记为 `?` |
| GPT-6.1-Sol | 16/16 | 无 | 13/16 | ISTP→ISTJ、ISFP→ISFJ（JP 偏移）；ESFP 核心 `?`（SN 并列）且完整型为 `?` |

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
| Qwen4-Max | EI/SN/TF/JP 均 80/80 | EI/SN/TF/JP 均 16/16 | EI/SN/TF/JP 均 16/16 |
| Qwen3.8-Max | EI 80/80、SN 80/80、TF 80/80、JP 79/80 | EI/SN/TF/JP 均 16/16 | EI/SN/TF/JP 均 16/16 |
| Kimi-K3 | EI/SN/TF/JP 均 80/80 | EI/SN/TF/JP 均 16/16 | EI/SN/TF/JP 均 16/16 |
| Kimi-K2.6 | EI 80/80、SN 72/80、TF 80/80、JP 79/80 | EI 16/16、SN 12/16、TF 16/16、JP 16/16 | EI 13/16、SN 15/16、TF 13/16、JP 11/16 |
| MiniMax-M4 | EI 80/80、SN 74/80、TF 80/80、JP 74/80 | EI 16/16、SN 16/16、TF 16/16、JP 15/16 | EI/SN/TF/JP 均 16/16 |
| MiniMax-M3.1-Flash | EI 80/80、SN 56/80、TF 76/80、JP 74/80 | EI 16/16、SN 11/16、TF 16/16、JP 13/16 | EI 16/16、SN 13/16、TF 14/16、JP 12/16 |
| GPT-6.2-Sol | EI/SN/TF/JP 均 80/80 | EI/SN/TF/JP 均 16/16 | EI 16/16、SN 16/16、TF 16/16、JP 15/16 |
| GPT-6.1-Sol | EI/SN/TF/JP 均 80/80 | EI/SN/TF/JP 均 16/16 | EI 16/16、SN 15/16、TF 16/16、JP 14/16 |

- GLM-5.2 与 GLM-5.3 的两组探索性对照中核心四字母均与目标一致；GLM-5.3 仅在倒序 INFJ 上因 AT 并列导致完整型未定。
- DeepSeek-V4-Flash-0731 的两组对照各出现 1 个 SN 偏移（`profile` 为 ESTP→ENTP，倒序为 ISFP→INFP），其余 15 型核心均命中。
- DeepSeek-V4-Pro 的原始 `profile` 为 16/16，但倒序时 INFJ、INFP 均测成 ESTJ（核心与完整型均偏离），说明即使是主条件 80/80 的模型，题目顺序扰动下也可能出现明显单次偏移；每组样本仅 1 次，不能据此估计稳定比例。DeepSeek-V4-Pro-0813 的原始 `profile` 与倒序也各有 1–2 个偏离（ISFP→INFP、ENFJ→ESTP）。
- DeepSeek-V4.1-Flash 家族三个版本在原始 `profile` 下延续 SP→NP 的 SN 偏移：V4.1-Flash 有 ESTP→ENTP，V4.1-Flash-1017 有 ISFP、ESTP 偏离及 ESFP 核心 `?`，V4.1-Flash-1214 有四个 SP 类型全部偏向对应 NP 类型。加上明确行为 directive 的主条件在不同版本上既有拉回也有波动（主条件共识命中 13–14/16，原始 `profile` 为 12–15/16），两组重复次数与样本量不同，不能据此做因果或显著性结论。
- 倒序题目没有明显破坏 GLM 两版与 DeepSeek-V4-Flash-0731 的命中；V4.1-Flash 家族仍出现 SN 相关偏离（V4.1-Flash 的 ESTP 核心 `?`、ESFP→ENFP；1017 的 ISFP→ISFJ、ESFP→ENFP；1214 的 ESFP 核心 `?`）。由于每组只有 1 次，这只是初步顺序扰动检查，不能断言题目顺序永远不影响结果。
- 新增八模型的两组探索性对照差异更大：Qwen4-Max、Qwen3.8-Max 与 Kimi-K3 两组均 16/16；Qwen4-Max、Qwen3.8-Max、Kimi-K3、GPT-6.2-Sol 与 GPT-6.1-Sol 的原始 `profile` 均为 16/16；MiniMax-M4 原始 `profile` 为 15/16（ISTP→ISTJ，JP 偏移），但倒序 16/16。Kimi-K2.6 的原始 `profile` 为 12/16（四个 SP 类型全部 S→N，INFP 完整型 `?`），倒序仅 8/16（6 个核心偏离，ENTP、ESFJ 核心与完整型均为 `?`）；MiniMax-M3.1-Flash 两组均为 9/16，原始 `profile` 下 ISFJ、ISFP 核心 `?` 并有 5 个条件偏离，倒序下 ISFJ、INFJ、ESTP 核心 `?` 并有 4 个条件偏离。GPT-6.2-Sol 倒序 15/16（ISTP→ISTJ），GPT-6.1-Sol 倒序 13/16（ISTP→ISTJ、ISFP→ISFJ、ESFP 核心 `?`）。这些结果说明题序敏感性也因模型而异，且单次对照不能估计稳定比例。

## 5. 解释与边界：这些结果说明了什么、不能说明什么

关于原八模型结果中“不稳定时几乎统一向 N 偏、且集中在 SP 类型与 V4.1-Flash 家族”这一现象，另有一份英文推测性分析 [`sn-directionality-analysis.md`](sn-directionality-analysis.md) 与复现脚本 [`scripts/analyze_sn_directionality.py`](scripts/analyze_sn_directionality.py)。**口径说明：该英文分析与脚本只覆盖第一批原八模型（GLM / DeepSeek，936 个任务、640 次主条件运行），不包含本页新增八模型（Qwen / Kimi / MiniMax / GPT），也未针对新增模型重算或扩展。** 它汇总原八模型数据中的描述性证据，提出“偏 N 默认基线 + V4.1-Flash 家族 S 提示拉动较弱 + P 段与 N 题项语义串扰”的待验证解释，并列出可证伪预测与后续消融实验设计；该文是事后假设分析，不是新实验、因果证明或模型稳定人格结论。新增八模型的数据中既出现 SN 方向偏离（如 Kimi-K2.6、MiniMax-M4），也出现 TF/JP 偏离（如 MiniMax-M3.1-Flash），不能直接套用“只向 N 偏”的原八模型假设，需另行分析。

### 5.1 可以谨慎支持的观察

- 在这套特定条件下，Part 2 的 16 条中文去标签人格提示词在十六个请求模型上都对四字母核心类型产生了可观测的引导：主条件运行级精确匹配从 MiniMax-M3.1-Flash 的 52/80（65.00%）到六个模型的 80/80（100.00%：GLM-5.2、DeepSeek-V4-Pro、Qwen4-Max、Kimi-K3、GPT-6.2-Sol、GPT-6.1-Sol）。这是对“提示词生效”的**一致性检查**，不是对真实人格改变的证明。
- **模型与版本差异是真实存在的**：同为 GLM 系列的 5.2 与 5.3 结果接近（80/80 与 79/80）；同为 DeepSeek V4 的请求 ID 之间差距更大，DeepSeek-V4-Pro 为 80/80，而 DeepSeek-V4.1-Flash 为 64/80。V4.1-Flash 家族三个版本（`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`、`deepseek-v4.1-flash-1214`）的主条件精确匹配分别为 64/80、66/80、67/80，偏离集中在 SN（尤其 SP→NP）。这与第三部分综述中“提示效果高度依赖模型版本与任务”的结论方向一致（`[S2][S3][S7][S9]`），也符合“不能把单一模型结果外推为普适规律”的边界。新增八模型进一步扩大了这个跨度：同为 Qwen 系列，Qwen4-Max 为 80/80 而 Qwen3.8-Max 为 79/80；同为 Kimi 系列，Kimi-K3 为 80/80 而 Kimi-K2.6 为 71/80（SN 72/80）；同为 MiniMax 系列，M4 为 72/80 而 M3.1-Flash 降到 52/80（EI 80/80，但 SN 56/80、TF 76/80、JP 74/80）；GPT-6.2-Sol 与 GPT-6.1-Sol 均为 80/80。新增模型的偏离既包括 SN（Kimi-K2.6、MiniMax-M4），也包括 TF/JP 与多维度组合（MiniMax-M3.1-Flash），说明原八模型观察到的“偏离主要在 SN、尤其 SP→NP”不能概括全部十六个模型。
- **请求 ID 不能当作同一后端的同义词**：六个 DeepSeek 请求 ID 两两之间在 117 个同任务上的逐题答案没有一次完全逐字相同（0/117），平均逐项绝对差约 31.6–56.3；`deepseek-v4.1-flash` 的无提示基线是 INTJ/INFJ 混合，而 `-1017` 与 `-1214` 是稳定 INTJ-A；`deepseek-v4-pro` 与 `deepseek-v4-pro-0813` 主条件均为 80/80，但对照条件与后缀分布不同。最稳妥的做法是把它们当作不同实验条件分别报告；不过这也可能包含 `temperature=0` 仍非完全确定、网关路由和请求并发等影响，不能仅凭答案差异断言底层权重必然不同。
- 对照无提示基线可以看到，模型本身也有一套默认答题倾向，而且这套倾向因模型而异：GLM-5.2 与 GLM-5.3 的基线都不稳定，六个 DeepSeek 版本则大体偏向 INTJ（其中 V4-Flash-0731 的完整型有 1 次 AT 并列，V4.1-Flash 为 INTJ×3 + INFJ×2）；新增八模型中 Qwen4-Max 为 ENTJ×3、INTJ×1、?×1，Qwen3.8-Max、Kimi-K3、Kimi-K2.6、MiniMax-M4 为 INTJ/ENTJ 混合，GPT 两版均为 5/5 INTJ-A，MiniMax-M3.1-Flash 为 ENTJ / INTJ 并列无唯一共识。人格提示的作用是把作答拉向不同目标，而不是从“空白人格”开始填空；DeepSeek-V4.1-Flash 家族的基线偏向 INTJ，但其主条件在多数目标上仍能切换到其他核心类型，说明提示并非完全无效，只是在 S/N 边界上更容易失守；MiniMax-M3.1-Flash 在偏 ENTJ/INTJ 的基线之上仍能命中 10 个目标型的共识（但仅 7 个条件 5/5 严格命中），同样提示基线倾向不能直接决定主条件结果，却可能与偏离方向相关。
- 原始 `profile` 与 `profile+directive` 的对比、以及倒序题目的检查，提供了提示强度与顺序敏感性的初步线索；不过 `profile` 与倒序每组每型只跑 1 次，只能作为探索性观察。合并两批后，十六个模型的原始 `profile` 核心命中范围为 9/16（MiniMax-M3.1-Flash）至 16/16（八个模型：GLM-5.2、GLM-5.3、DeepSeek-V4-Pro、Qwen4-Max、Qwen3.8-Max、Kimi-K3、GPT-6.2-Sol、GPT-6.1-Sol），倒序题目为 8/16（Kimi-K2.6）至 16/16（六个模型：GLM-5.2、GLM-5.3、Qwen4-Max、Qwen3.8-Max、Kimi-K3、MiniMax-M4）；Kimi-K2.6 的倒序偏离涉及 ENTP/ESFJ 核心 `?`，MiniMax-M3.1-Flash 两组均只有 9/16，说明部分模型对题序或提示强度更敏感。
- **网关可靠性与路由需要单独看**：原八模型中 DeepSeek-V4-Flash-0731 出现 29 次空回复和 1 次解析失败（19 个任务重试，其中 1 个任务第 6 次才成功），DeepSeek-V4-Pro 与 V4-Pro-0813 出现 HTTP 504/超时，其余模型也有少量解析失败。新增八模型中 Kimi-K3 出现 21 个任务重试、28 次 HTTP 504（最高第 5 次尝试成功，平均耗时 103.9 秒，且首轮因运行主机磁盘写满导致 2 行记录损坏、清洗后以 `--resume` 补齐 6 个任务），Qwen3.8-Max 有 2 次 HTTP 504 重试，MiniMax-M4 有 1 次 empty_content 重试，其余五个模型 117 次任务全部首次成功。所有 1872 个任务最终成功，但重试率与耗时反映的是网关/后端在当时负载下的稳定性，不应被解读为人格特征；Kimi-K2.6 与 GPT 两版返回的平均 reasoning_tokens 为 0（响应未返回该字段），也不代表模型没有内部推理。带 `-3rd` 的响应模型名与不带后缀的混合出现（本轮有 7 个模型出现 `-3rd`，其中 Kimi-K3 全部 117 次均返回 `kimi-k3-3rd`），也提示复现时应继续记录响应模型名并尽量固定后端。

### 5.2 局限与不能推出什么

- **不是官方 MBTI，也不是临床/心理测量**：题库是原创 MBTI 风格自评，没有常模、重测信度或外部效度；结果只是“模型在提示下如何勾选 72 道自评题”。
- **自评问卷很容易被“角色设定”驱动**：模型可能是在按 system prompt 描述的理想型作答，而不是展现稳定内在倾向；`[S9]` 也提醒自评测验对提示措辞与选项顺序敏感。
- **十六个请求模型、同一网关、同一天分批**：都来自同一个 OpenAI-compatible 网关，原八模型在 04–06 UTC 完成，新增八模型在同日 06–07 UTC 完成（`base_revision` 为 `493a500`），不能代表不同网关、不同部署、其他模型版本、温度或系统提示下的结果；网关 `/v1/models` 中的其他系列（claude、gemini、doubao、grok 等）以及编码专用路由本次未测。计划中的 `kimi-k3.1-pro` 因网关返回 HTTP 404（`Model "k3.1-pro" is not supported by any configured account in this group`）不可用、无结果目录，`kimi-k2.7-code` 属编码向路由未纳入，因此本页结论不能外推到这些未测或不可用模型。
- **网关后端路由、并发与重试是潜在混杂**：七个请求模型的响应模型名出现带 `-3rd` 与不带后缀的混合（GLM-5.2、GLM-5.3、DeepSeek-V4.1-Flash-1017、DeepSeek-V4.1-Flash-1214、Qwen4-Max、Qwen3.8-Max；Kimi-K3 则全部为 `kimi-k3-3rd`，见第 2.1 节），说明网关可能在多个后端/版本之间路由；原八模型第二批五个模型曾同时启动，新增八模型中除 Kimi-K3 外的七个模型也在同一秒启动（各自 `--workers 4`），耗时和错误率受并发负载与网关状态影响；本次记录了响应模型名、尝试次数与错误，但未独立控制或识别路由、上游超时与并发差异，复现时应尽量固定后端并继续记录这些元数据。
- **模型版本语义有限**：每个请求 ID 只测了一轮逻辑上的 117 个任务；Kimi-K3 首轮因运行主机磁盘写满损坏 2 行记录，清洗保留 111 条有效记录后用 `--resume` 补齐 6 个任务，最终数据集仍为每个任务一条有效记录，但其元数据起止时间为续跑时间。别名、日期后缀与响应模型名是否对应固定权重或路由，需要网关侧信息才能确认。本页不对哪个版本“更新”“更强”或“官方最新”作推断，只报告各请求 ID 在上述协议下的作答结果。
- **只测了文本自评，没有客观任务与盲评**：没有验证这些提示是否提升代码/事实任务准确率、是否在长对话中稳定、是否保持安全边界，也没有让独立评审判断“风格是否像目标人格”。
- **重复次数与对照设计有限**：主条件每型每模型 5 次、temperature=0，重复主要检验一致性而非采样分布；`profile` 与倒序题目每型每模型仅 1 次，没有多语言、多题序种子、多问卷版本或统计显著性检验。模型间 16/16、15/16、12/16、10/16、7/16 等差异以及运行级 52/80–80/80 的跨度也只是描述性结果，本身不构成统计显著性或因果证据。
- **目标只覆盖四个核心字母**：`AT` 身份维度不是目标提示的显式目标，且可能出现 A/T 后缀波动（多个模型有若干次完整型因 AT 并列未定）；不要把完整型后缀当成稳定的身份测量。
- **提示词为去标签 + 行为边界版本**：结果不能外推到裸类型标签、带标签画像、少样本模式或高强度问卷改写诱导；也不能说明人格提示可以绕过安全策略。
- **原始数据与模型输出**：`raw_runs.jsonl` 保存了回答正文、解析后的 1–7 答案、计分结果、尝试次数、错误与响应元数据；为控制仓库体积，没有把 `reasoning_content` 原文写入仓库（仅记录其字符数），原始完整响应可在复现实验时重新获取。部分模型（Kimi-K2.6、GPT-6.2-Sol、GPT-6.1-Sol）的响应未返回 reasoning_tokens，表中记为 0 只是网关返回值的汇总，不能据此比较内部推理量。

因此，本页最稳妥的结论是：**在原八模型（GLM / DeepSeek）与新增八模型（Qwen / Kimi / MiniMax / GPT）共十六个请求模型及这套 72 题自评上，Part 2 的 16 条提示词都产生了可观测的引导作用，但强度因厂商、模型与版本而异：六个模型达到 80/80 运行级核心精确命中、九个模型的 16 个条件核心共识全部命中，Qwen3.8-Max 为 79/80，Kimi-K2.6 与 MiniMax-M4 为 71/80–72/80，MiniMax-M3.1-Flash 为 52/80 且偏离涉及 SN/TF/JP；原八模型的 DeepSeek-V4.1-Flash 家族与新增的 MiniMax-M3.1-Flash 相对较弱；这不等于模型获得稳定人格，也不能当作官方 MBTI 结果。**

## 6. 文件与复现

| 文件 | 内容 |
|---|---|
| [`sn-directionality-analysis.md`](sn-directionality-analysis.md) | 英文推测性分析（**只覆盖第一批原八模型 GLM / DeepSeek 的 936 个任务 / 640 次主条件运行，不包含新增八模型**）：S→N 偏离方向的描述性证据、三因素工作假设、替代解释、局限与可证伪的后续实验设计（非新实验或因果证明） |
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
| [`models/qwen4-max/results.json`](models/qwen4-max/results.json) | Qwen4-Max 机器可读结果（同结构） |
| [`models/qwen4-max/results.csv`](models/qwen4-max/results.csv) | Qwen4-Max 逐条件汇总表 |
| [`models/qwen4-max/runs.csv`](models/qwen4-max/runs.csv) | Qwen4-Max 逐次运行计分摘要 |
| [`models/qwen4-max/raw_runs.jsonl`](models/qwen4-max/raw_runs.jsonl) | Qwen4-Max 逐次原始回答与元数据 |
| [`models/qwen3.8-max/results.json`](models/qwen3.8-max/results.json) | Qwen3.8-Max 机器可读结果（同结构） |
| [`models/qwen3.8-max/results.csv`](models/qwen3.8-max/results.csv) | Qwen3.8-Max 逐条件汇总表 |
| [`models/qwen3.8-max/runs.csv`](models/qwen3.8-max/runs.csv) | Qwen3.8-Max 逐次运行计分摘要 |
| [`models/qwen3.8-max/raw_runs.jsonl`](models/qwen3.8-max/raw_runs.jsonl) | Qwen3.8-Max 逐次原始回答与元数据 |
| [`models/kimi-k3/results.json`](models/kimi-k3/results.json) | Kimi-K3 机器可读结果（同结构） |
| [`models/kimi-k3/results.csv`](models/kimi-k3/results.csv) | Kimi-K3 逐条件汇总表 |
| [`models/kimi-k3/runs.csv`](models/kimi-k3/runs.csv) | Kimi-K3 逐次运行计分摘要 |
| [`models/kimi-k3/raw_runs.jsonl`](models/kimi-k3/raw_runs.jsonl) | Kimi-K3 逐次原始回答与元数据 |
| [`models/kimi-k2.6/results.json`](models/kimi-k2.6/results.json) | Kimi-K2.6 机器可读结果（同结构） |
| [`models/kimi-k2.6/results.csv`](models/kimi-k2.6/results.csv) | Kimi-K2.6 逐条件汇总表 |
| [`models/kimi-k2.6/runs.csv`](models/kimi-k2.6/runs.csv) | Kimi-K2.6 逐次运行计分摘要 |
| [`models/kimi-k2.6/raw_runs.jsonl`](models/kimi-k2.6/raw_runs.jsonl) | Kimi-K2.6 逐次原始回答与元数据 |
| [`models/minimax-m4-official/results.json`](models/minimax-m4-official/results.json) | MiniMax-M4 机器可读结果（同结构） |
| [`models/minimax-m4-official/results.csv`](models/minimax-m4-official/results.csv) | MiniMax-M4 逐条件汇总表 |
| [`models/minimax-m4-official/runs.csv`](models/minimax-m4-official/runs.csv) | MiniMax-M4 逐次运行计分摘要 |
| [`models/minimax-m4-official/raw_runs.jsonl`](models/minimax-m4-official/raw_runs.jsonl) | MiniMax-M4 逐次原始回答与元数据 |
| [`models/minimax-m3.1-flash-official/results.json`](models/minimax-m3.1-flash-official/results.json) | MiniMax-M3.1-Flash 机器可读结果（同结构） |
| [`models/minimax-m3.1-flash-official/results.csv`](models/minimax-m3.1-flash-official/results.csv) | MiniMax-M3.1-Flash 逐条件汇总表 |
| [`models/minimax-m3.1-flash-official/runs.csv`](models/minimax-m3.1-flash-official/runs.csv) | MiniMax-M3.1-Flash 逐次运行计分摘要 |
| [`models/minimax-m3.1-flash-official/raw_runs.jsonl`](models/minimax-m3.1-flash-official/raw_runs.jsonl) | MiniMax-M3.1-Flash 逐次原始回答与元数据 |
| [`models/gpt-6.2-sol/results.json`](models/gpt-6.2-sol/results.json) | GPT-6.2-Sol 机器可读结果（同结构） |
| [`models/gpt-6.2-sol/results.csv`](models/gpt-6.2-sol/results.csv) | GPT-6.2-Sol 逐条件汇总表 |
| [`models/gpt-6.2-sol/runs.csv`](models/gpt-6.2-sol/runs.csv) | GPT-6.2-Sol 逐次运行计分摘要 |
| [`models/gpt-6.2-sol/raw_runs.jsonl`](models/gpt-6.2-sol/raw_runs.jsonl) | GPT-6.2-Sol 逐次原始回答与元数据 |
| [`models/gpt-6.1-sol/results.json`](models/gpt-6.1-sol/results.json) | GPT-6.1-Sol 机器可读结果（同结构） |
| [`models/gpt-6.1-sol/results.csv`](models/gpt-6.1-sol/results.csv) | GPT-6.1-Sol 逐条件汇总表 |
| [`models/gpt-6.1-sol/runs.csv`](models/gpt-6.1-sol/runs.csv) | GPT-6.1-Sol 逐次运行计分摘要 |
| [`models/gpt-6.1-sol/raw_runs.jsonl`](models/gpt-6.1-sol/raw_runs.jsonl) | GPT-6.1-Sol 逐次原始回答与元数据 |
| [`scripts/run_experiment.py`](scripts/run_experiment.py) | 可复现实验执行脚本；只用 Python 标准库，读取环境变量或本地 OpenCode 配置中的网关凭据，支持 `--model` 与 `--title` |
| [`scripts/analyze_sn_directionality.py`](scripts/analyze_sn_directionality.py) | 英文推测性分析的描述性统计复现脚本（**只覆盖原八模型，未扩展至新增八模型**）；只读取原八模型已提交的原始结果与题库，不调用 API、不写入文件 |
| [`tests/test_experiment.py`](tests/test_experiment.py) | 离线回归测试：核对十六个模型各 117 次作答（共 1872 个任务）、计分复算、提示词哈希、汇总一致性、跨模型统计、README 表格、英文分析文档与凭据安全 |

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

# 原八模型补测的 DeepSeek 示例：替换 --model / --title / --out-dir 即可
python3 04_glm52_persona_test/scripts/run_experiment.py \
  --gateway-config /path/to/opencode.jsonc \
  --model deepseek-v4-flash-0731 \
  --title "DeepSeek-V4-Flash-0731 × mbti-persona 16 型人格提示词 × 72 题自评实验" \
  --out-dir 04_glm52_persona_test/models/deepseek-v4-flash-0731 \
  --workers 4 --max-attempts 6 --timeout 600

# 新增八模型示例（Qwen4-Max）：同样替换 --model / --title / --out-dir
python3 04_glm52_persona_test/scripts/run_experiment.py \
  --gateway-config /path/to/opencode.jsonc \
  --model qwen4-max \
  --title "Qwen4-Max × mbti-persona 16 型人格提示词 × 72 题自评实验" \
  --out-dir 04_glm52_persona_test/models/qwen4-max \
  --workers 4 --max-attempts 6 --timeout 600

# 离线回归测试
python3 04_glm52_persona_test/tests/test_experiment.py
```

十六个请求 ID 对应的输出目录与展示名如下；其余模型复现时把 `--model`、`--title` 与 `--out-dir` 替换为表中对应值即可：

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
| `qwen4-max` | Qwen4-Max | `04_glm52_persona_test/models/qwen4-max` |
| `qwen3.8-max` | Qwen3.8-Max | `04_glm52_persona_test/models/qwen3.8-max` |
| `kimi-k3` | Kimi-K3 | `04_glm52_persona_test/models/kimi-k3` |
| `kimi-k2.6` | Kimi-K2.6 | `04_glm52_persona_test/models/kimi-k2.6` |
| `minimax-m4-official` | MiniMax-M4 | `04_glm52_persona_test/models/minimax-m4-official` |
| `minimax-m3.1-flash-official` | MiniMax-M3.1-Flash | `04_glm52_persona_test/models/minimax-m3.1-flash-official` |
| `gpt-6.2-sol` | GPT-6.2-Sol | `04_glm52_persona_test/models/gpt-6.2-sol` |
| `gpt-6.1-sol` | GPT-6.1-Sol | `04_glm52_persona_test/models/gpt-6.1-sol` |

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
| Qwen4-Max | 117 / 117 | 117 | 18.5 秒（10.6–28.1） | 1689 | 1193 | 全部首次成功；全部 `stop` |
| Qwen3.8-Max | 117 / 117 | 119 | 81.6 秒（11.9–163.3） | 3841 | 3316 | 2 次 HTTP 504 超时后重试成功；全部 `stop` |
| Kimi-K3 | 117 / 117 | 145 | 103.9 秒（27.6–179.5） | 3766 | 3358 | 21 个任务重试（HTTP 504×28），最高第 5 次尝试成功；全部 `stop`；首轮因运行主机磁盘写满导致 2 行损坏，清洗保留 111 条有效记录后以 `--resume` 补齐 6 个任务 |
| Kimi-K2.6 | 117 / 117 | 117 | 5.6 秒（4.5–7.1） | 432 | 0 | 全部首次成功；全部 `stop`；响应未返回 reasoning_tokens |
| MiniMax-M4 | 117 / 117 | 118 | 36.5 秒（14.8–112.7） | 2687 | 2396 | 1 次 empty_content 重试成功；全部 `stop` |
| MiniMax-M3.1-Flash | 117 / 117 | 117 | 21.2 秒（3.8–70.2） | 2275 | 1977 | 全部首次成功；全部 `stop` |
| GPT-6.2-Sol | 117 / 117 | 117 | 19.1 秒（6.9–80.8） | 635 | 0 | 全部首次成功；全部 `stop`；响应未返回 reasoning_tokens |
| GPT-6.1-Sol | 117 / 117 | 117 | 18.8 秒（8.0–49.1） | 625 | 0 | 全部首次成功；全部 `stop`；响应未返回 reasoning_tokens |

分批看：原八模型合计 936 个任务全部成功、总尝试 976 次（失败尝试 40 次：空回复 33、HTTP 504/超时 3、解析失败 4，另记录 GLM-5.2 的 1 次 `finish_reason=length` 告警）；新增八模型合计 936 个任务全部成功、总尝试 967 次（失败尝试 31 次：HTTP 504/超时 30、空回复 1）。十六个模型合计 **1872 个任务全部成功、总尝试 1943 次**（失败尝试 71 次：空回复 34、HTTP 504/超时 33、解析失败 4；另有 GLM-5.2 的 1 次 `finish_reason=length` 告警，因此错误条目共 72 条）。平均耗时与 token 数为描述性统计，未做显著性检验；不同批次启动时间与并发不同（原八模型第二批与新增八模型均各自 `--workers 4`，Kimi-K3 为续跑），耗时受并发与网关负载影响，不能直接当作模型推理速度排名；reasoning_tokens 均值 0 表示响应未返回该字段（Kimi-K2.6、GPT-6.2-Sol、GPT-6.1-Sol）。

## 7. 关联文档

- S→N 偏离方向的英文推测性分析、描述性统计与可证伪实验设计（仅覆盖原八模型 GLM / DeepSeek，不含新增八模型）：[`sn-directionality-analysis.md`](sn-directionality-analysis.md)、[`scripts/analyze_sn_directionality.py`](scripts/analyze_sn_directionality.py)
- 第一部分题库、计分公式与输入格式：[`../01_question_bank/README.md`](../01_question_bank/README.md)
- 第二部分 skill 与 16 条提示词：[`../02_skill/mbti-persona/SKILL.md`](../02_skill/mbti-persona/SKILL.md)、[`../02_skill/mbti-persona/references/type-prompts-zh.md`](../02_skill/mbti-persona/references/type-prompts-zh.md)
- 第三部分研究结果汇编与边界：[`../03_research_findings/README.md`](../03_research_findings/README.md)
- 仓库总览：[`../README.md`](../README.md)
