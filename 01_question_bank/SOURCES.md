# 外部题库调研与来源说明

本文件记录在编写 `01_question_bank` 原创题库前，对公开可得的 16 型人格 / MBTI 风格题库所做的调研、版权判断与取舍。核查日期：2026-12-20。

## 1. 结论速览

| 来源 | 内容 | 许可 / 版权状态 | 是否直接纳入本仓库 | 原因 |
|---|---|---|---|---|
| **16Personalities 官方测试**（NERIS） | 60 题英文自评，7 点量表；官网实时计分 | 题目与量表文本为 16Personalities / NERIS 版权内容，非开放许可 | 否 | 不能把第三方专有题目以 MIT 重新发布；官方计分键未公开 |
| **`spcl/MBTI-in-Thoughts`（MiT）** | `src/MBTITest/mbti_test.csv`：60 条英文题干；`plot.py`：调用 16Personalities 接口计分；`priming/`：16 型英文画像 | 仓库代码为 BSD 3-Clause（© 2025 ETH Zurich），要求引用 Besta et al. (2025)；题目文本来源为 16Personalities，BSD 是否覆盖题目存疑 | 否（题目未复制；画像用于第二部分并保留许可与引用） | 题干可用但缺少维度/正反向键；版权链条不清 |
| **`Epsilondelta-ai/claw-mbti`** | `src/data/questions.ts`：另一套 60 条英文题干，带 `dimension`、`direction`、`weight`；`16P_Scoring_Final.pdf`：声称“全部经 API 确认”的计分表 | 仓库未见单独 `LICENSE` 文件（`package.json` 标记 `private:true`）；内容来源与授权不明 | 否 | 题目与 MiT 版本不同，且元数据与题干语义多处明显矛盾；PDF 映射继承了同样的问题 |
| **本仓库原创题库** | 72 题双语（核心 60 + 身份 12），显式维度、面向、正反向键与计分脚本 | MIT（本仓库贡献者原创） | 是 | 可自由再发布、可复核、可测试；避免版权与错误键控 |

> 说明：上表仅记录调研事实与工程判断，不构成法律意见。若需商用或正式测评，请自行取得相应授权并咨询专业人士。

## 2. 16Personalities 60 题与 MiT

- 16Personalities 免费测试入口：<https://www.16personalities.com/free-personality-test>
- MiT 仓库：<https://github.com/spcl/MBTI-in-Thoughts>
- MiT 论文：Maciej Besta et al. (2025), *Psychologically Enhanced AI Agents*, arXiv:2509.04343，<https://arxiv.org/abs/2509.04343>
- 许可文件：<https://github.com/spcl/MBTI-in-Thoughts/blob/main/LICENSE>（BSD 3-Clause，© 2025 ETH Zurich；要求引用 Besta et al. 2025）

核查发现：

1. `src/MBTITest/mbti_test.csv` 只有 `id,statement` 两列（60 条英文陈述），**不含** `dimension`、正反向键或权重列。
2. MiT 的计分方式是让被测对象对 60 题给出 `<Rating>` 选项，再把答案 `-3…+3` 提交到 `https://www.16personalities.com/test-results` 类接口，由 16Personalities 返回五维分数；也就是说其仓库本身不包含本地计分键。
3. `src/MBTITest/plot.py` 虽内嵌了一份 60 题 payload（与 CSV 基本对应），但其 `judge_16` 只负责把接口返回的五维分数映射成 `E/I`、`S/N`、`T/F`、`J/P`、`A/T` 与角色名，**不是**题目级计分键。
4. MiT 的 `priming/priming_mbti.json` 与 `priming/priming_without_mention_of_mbti.json` 提供 16 型详细英文画像，属于第二部分可直接复用的开放资源（已保留其许可与引用，见 `../THIRD_PARTY_NOTICES.md`）。

## 3. `claw-mbti` 元数据问题

仓库：<https://github.com/Epsilondelta-ai/claw-mbti>

其 `src/data/questions.ts` 的 60 条英文题干与 MiT CSV 不同（例如第 1 题是 “Complex and novel ideas excite you more than simple and straightforward ones.”，而 MiT 第 1 题是 “You spend a lot of your free time exploring various random topics that pique your interest.”）。更关键的是，其 `dimension` / `direction` / `weight` 标注看起来是**按题号位置套用某种模板**，而非按题干语义逐题确定，因而出现大量明显错配，例如：

| 题号 | 题干（`claw-mbti`） | 该仓库标注 | 语义上更合理的归属 |
|---:|---|---|---|
| 11 | “You tend to worry about how your actions will affect others for a long time after completing a task.” | `SN` / `S` / weight 4 | 更像 `AT`（担忧、反刍）或 `TF`（顾及他人） |
| 12 | “Your personal work style is closer to spontaneous bursts of energy than organized and consistent efforts.” | `TF` / `T` / weight 1 | 明显是 `JP`（自发性 vs 有条理） |
| 17 | “You usually find it difficult to relax when there is an upcoming event that you're not sure about.” | `TF` / `F` / weight 4 | 更像 `AT`（压力与担忧） |
| 18 | “It is often difficult for you to relate to other people's feelings.” | `SN` / `N` / weight 1 | 更像 `TF`（共情/情感理解） |
| 26 | “You find that following a set schedule reduces your productivity.” | `AT` / `Turb` / weight 3 | 更像 `JP`（对日程安排的态度） |
| 28 | “You feel more energetic and motivated after spending time with a few close friends rather than attending a large party.” | `JP` / `P` / weight 3 | 更像 `EI`（社交能量来源） |
| 32 | “You find it easy to stay relaxed and focused even when there is some pressure.” | `TF` / `F` / weight 4 | 更像 `AT`（压力下的稳定） |
| 45 | “In your opinion, it is sometimes better to do what feels right, rather than what makes logical sense.” | `SN` / `S` / weight 4 | 明显是 `TF`（情感 vs 逻辑决策） |
| 47 | “You find it difficult to agree with the decisions your group makes, if you disagree with them personally.” | `TF` / `F` / weight 4 | 更接近 `TF/T` 或独立性，不是典型 F 表述 |

其 `16P_Scoring_Final.pdf` 标题声称 “ALL CONFIRMED via individual API tests”，但表中将 `Q11` 标为 `SN`、`Q12` 标为 `TF`、`Q18` 标为 `SN` 等，与上表相同的题号位置模式一致；因此该 PDF 不能作为可信的官方计分键，本仓库未采用其数据。

> 这也解释了为什么 `01_question_bank` 不直接把网上现成的“60 题 + 维度标注”拼在一起：**题号位置模式不能替代逐题语义核查**。

## 4. 本仓库题库的原创性说明

- 72 条题干（含英文与中文）均为本仓库在 2026 年为第一部分专门编写，未逐字复制 16Personalities、MiT、`claw-mbti` 或其他受版权保护的量表文本。
- 维度框架采用公共领域的 MBTI 风格四分法（E/I、S/N、T/F、J/P）及 16Personalities 风格的第五维 A/T；具体题目、中文翻译、面向划分、正反向键与计分实现均为原创。
- 题库的平衡设计（每核心维度 8/7 双向键、身份维度 6/6、核心题交错排列、7 点量表、显式 `direction` 列）与计分脚本均可在 `data/questions.json` 与 `tests/test_score.py` 中复核。

## 5. 相关方法与批判性文献（影响题库使用边界）

- Gupta, A., Song, X., & Anumanchipalli, G. (2024). *Self-Assessment Tests are Unreliable Measures of LLM Personality*. BlackboxNLP 2024, pp. 301–314. <https://aclanthology.org/2024.blackboxnlp-1.20/>
- Hwang, S., Kim, Y., Kim, B., Shin, D., & Lee, H. (2026). *Personality Editing for Language Models through Adjusting Self-Referential Queries* (PALETTE). EACL 2026, pp. 3330–3351. <https://aclanthology.org/2026.eacl-long.153/>
- Zheng, M., Pei, J., Logeswaran, L., Lee, M., & Jurgens, D. (2024). *When “A Helpful Assistant” Is Not Really Helpful: Personas in System Prompts Do Not Improve Performances of Large Language Models*. Findings of EMNLP 2024, pp. 15126–15154. <https://aclanthology.org/2024.findings-emnlp.888/>

更多提示词相关来源见 [`../02_skill/mbti-persona/references/sources.md`](../02_skill/mbti-persona/references/sources.md)。
