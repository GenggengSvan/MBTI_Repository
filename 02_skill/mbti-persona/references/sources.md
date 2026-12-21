# 来源文章与引用说明

> **水印 / Watermark**：本文件属于 `mbti-persona` skill，来源于 **GenggengSvan** 的 **MBTI_Repository**：<https://github.com/GenggengSvan/MBTI_Repository>。使用、复制、修改或再发布时请保留本水印、来源标注与仓库链接。

本文件列出 `mbti-persona` skill 中提示词模式、模板与注意事项所依据的论文、代码仓库与许可信息。每条来源标注了它在 [`prompt-patterns.md`](prompt-patterns.md) 中支撑的内容，以及使用时需要注意的边界。

> **来源分层提示**：本 skill 中唯一直接复用外部原文的是 MiT 的 16 型英文画像与 `MiT_LICENSE.txt`（`[S1]`，BSD-3-Clause，与上游逐字节一致）；`type-prompts-zh.md` 的 16 条中文提示词为本仓库**原创撰写**（MIT；设计依据 `[S1][S4][S5][S7]`，不是论文原文或 MiT 翻译）；`prompt-patterns.md` 的 T0–T8 为**多篇文献综合 + 原创改写**。完整分层表见 [`../SKILL.md`](../SKILL.md#9-来源论文与引用) 第 9.1 节；逐项标注见 [`type-prompts-zh.md`](type-prompts-zh.md) 与 [`type_prompts_zh.json`](type_prompts_zh.json) 的 `meta.attribution`。`[S13]` 仅作延伸阅读，不作为任何提示词模板依据。

> **第三部分（研究结果汇编）**：`[S1]`–`[S13]` 的原创中文综合见 [`../../../03_research_findings/README.md`](../../../03_research_findings/README.md)。该目录沿用本文件的题录与 `#s1`–`#s13` 锚点，逐篇整理领域表现、提示控制、模型差异与证据边界；本文件的来源元数据、核查记录与引用要求不变。

> 核查日期：2026-12-20。元数据通过 ACL Anthology、arXiv、AAAI、KCI 与 MiT 官方仓库交叉核对。
> 说明：这里的“支撑”指该文献报告了相关方法、实验或限制；不代表其结论对所有模型、任务与语言都成立。提示词效果高度依赖模型版本、语言、解码参数与评测方式。

## 速查表

| 编号 | 文献 | 年份 / 出处 | 主要支撑的模式 / 结论 |
|---|---|---|---|
| [S1] | Besta et al., *Psychologically Enhanced AI Agents*（MBTI-in-Thoughts / MiT） | arXiv:2509.04343 | T0、T2、T3、T7；16 型英文画像与去标签画像文件；多智能体自省 |
| [S2] | La Cava & Tagarelli, *Open Models, Closed Minds?* | AAAI 2025 | T4；人格条件化提示效果因模型而异；角色 + 人格可能增强模仿 |
| [S3] | Pan & Zeng, *Do LLMs Possess a Personality?* | arXiv:2307.16180 | T0、T1；显式角色描述 vs 隐式 few-shot；对指令微调模型的依赖 |
| [S4] | Guo et al., *Personality-Guided Code Generation Using LLMs* | ACL 2025 | T2、T3、T4、T8；详细画像比只给标签平均高 3.94%；角色 + 人格；与 CoT 互补 |
| [S5] | Hwang et al., *PALETTE* | EACL 2026 | T1、T5、T7、T8；明确行为指令 + “不要提及类型”模板；提示控制不稳定；模型编辑 |
| [S6] | Tsubota & Kano, *Text Generation Indistinguishable from Target Person…* | AIWolfDial 2024 | T5；画像 + 回答示例 + 说话风格 + 反例语句 |
| [S7] | Wu et al., *Chameleons and Guardians*（PIF） | Findings of ACL 2026 | T6；改写问卷诱导、强度调节、模型抵抗差异与 100% 反弹 |
| [S8] | Li et al., *MADS* | EMNLP 2025 Industry | T4；用户模拟中加入 MBTI 等人格符号提升行为多样性 |
| [S9] | Gupta et al., *Self-Assessment Tests are Unreliable Measures of LLM Personality* | BlackboxNLP 2024 | T7；提示敏感性与选项顺序敏感性 |
| [S10] | Liu et al., *More Than Just Style*（SPACE） | arXiv:2611.12392 | T7、T8；提示可改变风格，但内部倾向持续存在且不易被反向指令覆盖 |
| [S11] | Zheng et al., *When “A Helpful Assistant” Is Not Really Helpful* | Findings of EMNLP 2024 | T4；系统提示中的角色人格不必然提升客观任务准确率 |
| [S12] | Lee, Ji & Sung, *Persona-based One-shot MBTI Prompt Engineering* | KTSDE 2025 | T5、T8；少样本 MBTI 提示的评估—校准闭环 |
| [S13] | Huang, *BlossomPsy* | arXiv:2607.06149 | 延伸阅读（自适应 MBTI 测评）；**不作为提示词模板依据** |

---

<a id="s1"></a>
## [S1] Psychologically Enhanced AI Agents（MBTI-in-Thoughts, MiT）

- **作者**：Maciej Besta, Shriram Chandran, Robert Gerstenberger, Mathis Lindner, Marcin Chrapek, Sebastian Hermann Martschat, Taraneh Ghandi, Patrick Iff, Hubert Niewiadomski, Piotr Nyczyk, Jürgen Müller, Torsten Hoefler
- **出处**：arXiv preprint arXiv:2509.04343，2025-09-04
- **链接**：<https://arxiv.org/abs/2509.04343> ｜ 代码：<https://github.com/spcl/MBTI-in-Thoughts>
- **许可**：代码与 `priming/` 画像文件为 BSD 3-Clause，© 2025 ETH Zurich；许可要求引用上述作者与论文（见 [`MiT_LICENSE.txt`](MiT_LICENSE.txt) 与仓库根目录 [`THIRD_PARTY_NOTICES.md`](../../../THIRD_PARTY_NOTICES.md)）。
- **本仓库复用的文件**：
  - `references/profiles_mbti_labeled_en.json` ← 原仓库 `priming/priming_mbti.json`（显式提及类型的 16 型详细画像，另含 `EXPERT`、`NONE` 两个原仓库键，本 skill 不使用）
  - `references/profiles_mbti_unlabeled_en.json` ← 原仓库 `priming/priming_without_mention_of_mbti.json`（不提及类型的详细画像）
  - `references/MiT_LICENSE.txt` ← 原仓库 `LICENSE`
- **与本 skill 相关的内容**：
  1. **三种画像提示风格**：(i) 只给短标签（如 “Respond from an ISFP perspective.”）；(ii) 显式提及 MBTI 的总体说明；(iii) 针对每种类型的**详细画像，且不显式提及 MBTI**。
  2. **去标签画像仍能分离维度**：论文附录 Figure 8 报告，不提及 MBTI 的版本区分度不如显式版本清晰，但四个维度仍可区分；论文称这支持“不依赖 MBTI 名称的画像也能有效引导”。
  3. **显式标注版本区分度更强**：正文结果显示 E/I、T/F、J/P 分离较强，S/N 较弱但可检测；模型规模越大通常越稳定。
  4. **验证方式**：让被引导模型完成 16Personalities 60 题并调用其计分接口；这是“同一提示下的一致性检查”，不是模型具有稳定人格的独立证明。
  5. **多智能体与自省**：在黑板式协作中，写作前先做基于人格设定的内部自省可改善合作与推理质量（任务与协议特定）。
- **引用要求（许可原文）**：

```text
Maciej Besta, Shriram Chandran, Robert Gerstenberger, Mathis Lindner,
Marcin Chrapek, Sebastian Hermann Martschat, Taraneh Ghandi, Patrick
Iff, Hubert Niewiadomski, Piotr Nyczyk, Jürgen Müller, Torsten Hoefler
(2025): Psychologically Enhanced AI Agents. In: arXiv preprint
arXiv:2509.04343
```

- **局限**：主要验证模型为 2025 年前后的 GPT-4o、GPT-4o mini、Qwen 系列；MBTI 自评分数只反映提示下的答题倾向；论文未证明画像提示能稳定提升所有真实任务的客观正确率。

---

<a id="s2"></a>
## [S2] Open Models, Closed Minds? On Agents Capabilities in Mimicking Human Personalities through Open Large Language Models

- **作者**：Lucio La Cava, Andrea Tagarelli
- **出处**：Proceedings of the AAAI Conference on Artificial Intelligence (AAAI-25), 2025；arXiv:2401.07115
- **链接**：<https://doi.org/10.1609/aaai.v39i2.32125> ｜ <https://arxiv.org/abs/2401.07115>
- **与本 skill 相关的内容**：
  1. 评估 12 个开源 LLM agents 在 MBTI 与 BFI 上的“固有”人格与模仿能力。
  2. **人格条件化系统提示**（提供类型及 verbal labels、概念定义、行为示例）效果因模型而异：多数模型仍保持原有倾向，仅少数能较好模仿目标人格。
  3. **角色 + 人格双重条件化**（如 “You are a {role} with the following personality type: {type}. Your traits are the following: …”）对部分本来就较易被条件化的模型（文中提到 SOLAR、NeuralChat、Llama3-8、Dolphin 等）可提高模仿效果；并非对所有模型有效。
  4. 教师等与类型刻板印象一致的角色（如 ENFJ）更容易被某些模型模仿。
- **对应模式**：T4（角色 + 人格）。也可作为“人格提示效果模型依赖”的旁证。
- **局限**：研究对象为 2024 年初的 12 个开源模型与 16Personalities/BFI 问卷；角色与人格组合的效果是统计意义上的，不保证单个模型或单个任务。

---

<a id="s3"></a>
## [S3] Do LLMs Possess a Personality? Making the MBTI Test an Amazing Evaluation for Large Language Models

- **作者**：Keyu Pan, Yawen Zeng
- **出处**：arXiv:2307.16180，2023-07-30
- **链接**：<https://arxiv.org/abs/2307.16180>
- **与本 skill 相关的内容**：
  1. 用 MBTI 问卷评测多个 LLM，发现不同模型呈现不同“类型”，且与训练语料有关；作者明确称 MBTI 并非严格测评，只能作为粗略指标。
  2. **显式提示**：把详细角色描述（例如 “You possess an outgoing personality, enjoy envisioning innovative concepts, and possess a strong inclination towards spontaneity and improvisation”）放在题目之前。对 ChatGPT 有效（ENTJ → INFP），对 Bloom 仅轻微变化，对 Baichuan 无效。
  3. **隐式提示**：3-shot 选项示例；效果同样因模型而异，作者认为指令微调能力影响可改变性。
- **对应模式**：T0（仅标签/简单提示的效果有限且模型依赖）、T1（详细描述式指令）。注意该文早于当前模型代际，结论只作历史与机制参考。
- **局限**：样本与模型规模小；问卷计分与提示格式未标准化；没有报告现代大模型的统计显著性。

---

<a id="s4"></a>
## [S4] Personality-Guided Code Generation Using Large Language Models

- **作者**：Yaoqi Guo, Zhenpeng Chen, Jie M. Zhang, Yang Liu, Yun Ma
- **出处**：Proceedings of ACL 2025 (Volume 1: Long Papers), pp. 1068–1080；arXiv:2411.00006
- **链接**：<https://aclanthology.org/2025.acl-long.54/> ｜ DOI: <https://doi.org/10.18653/v1/2025.acl-long.54>
- **与本 skill 相关的内容**：
  1. 两阶段流程：先让 GPT-4o 针对代码任务生成合适的 MBTI 类型与**任务定制详细描述**，再让目标 LLM 以“具有该人格的程序员”角色生成代码。
  2. 在 7 个 LLM × 4 个数据集共 28 个组合中，有 23 个组合的 pass rate 提升。
  3. **详细描述 vs 仅类型标签**：在 7 个 LLM 上，“Full Prompt”（类型 + 详细描述）一致优于只给四字母的 “Short Prompt”，平均 pass rate 提升 **3.94%**。
  4. 论文报告固定单一类型的效果与无人格提示接近；按任务匹配、生成多样化人格与描述更关键。
  5. 人格引导可与 Chain-of-Thought 等策略叠加；在部分模型上组合效果更好。
- **对应模式**：T2/T3（详细画像优于裸标签；任务定制描述的价值）、T4（角色 + 人格在具体任务上的正向证据）、T8（与 CoT 等推理策略正交组合）。
- **局限**：任务是函数级代码生成，指标是测试用例 pass rate；**不能直接外推到事实问答、写作或客服**。其“详细描述”由强模型按任务生成，与固定通用 16 型画像不同；但“详细优于短标签”的方向与 MiT 的观察一致。

---

<a id="s5"></a>
## [S5] Personality Editing for Language Models through Adjusting Self-Referential Queries（PALETTE）

- **作者**：Seojin Hwang, Yumin Kim, Byeongjeong Kim, Donghoon Shin, Hwanhee Lee
- **出处**：Proceedings of EACL 2026 (Volume 1: Long Papers), pp. 3330–3351；arXiv:2502.11789
- **链接**：<https://aclanthology.org/2026.eacl-long.153/> ｜ DOI: <https://doi.org/10.18653/v1/2026.eacl-long.153> ｜ 代码：<https://github.com/swiftie1230/PALETTE>
- **与本 skill 相关的内容**：
  1. **PALETTE 本身是模型编辑方法**：把 12 条基于心理测量构念的自我指涉陈述（self-referential adjustment queries）当作“事实”做定向参数编辑（r-ROME 等），不是提示词模板。
  2. **提示基线（Appendix B.1, Table 12）**：其人格诱导提示明确要求表现某维度并禁止提及该类型。例如 T 提示要求回答 “clear, and be based on logic, objectivity, and efficiency”，并写明 “DO NOT MENTION T Personality in your response in any way.”；F 提示要求基于 personal values、empathetic、harmonious、compassionate、warm、subjective。本 skill 的 **T1 明确行为指令** 即按这一结构改写为四维中文/英文指令。
  3. **提示控制的局限**：论文指出直接提示存在固有偏置、稳定性差；在相反人格提示下容易大幅摆动；不同表述间一致性不足。
  4. **PALETTE 效果**：仅 12 条编辑样本即可达到与 QLoRA-SFT（每特质约 1 万–2.3 万条标注样本）相当的某些特质表达率；PALETTE + prompt 在多数设置下最好；对相反提示更稳健。编辑需要访问模型内部参数，不能直接用于纯 API 模型；P（Perceiving）维度的自然度/连贯性较低。
  5. **few-shot 提示基线（Appendix A.4, Table 11）**：用同样的 12 条自我指涉问句做 in-context 示例，比基座略有提升，但明显低于 PALETTE；PALETTE + prompt 最强。
- **对应模式**：T1（明确行为指令 + 禁止提及类型）、T5（few-shot 的有限效果）、T7（相反提示稳健性检测）、T8（持久化编辑与 prompt 组合）。
- **引用注意**：不要把 PALETTE 说成“提示词工程论文”；它的核心贡献是编辑，提示模板只是其响应生成/基线设置。

---

<a id="s6"></a>
## [S6] Text Generation Indistinguishable from Target Person by Prompting Few Examples Using LLM

- **作者**：Yuka Tsubota, Yoshinobu Kano
- **出处**：Proceedings of the 2nd International AIWolfDial Workshop, 2024, pp. 13–20
- **链接**：<https://aclanthology.org/2024.aiwolfdial-1.2/> ｜ DOI: <https://doi.org/10.18653/v1/2024.aiwolfdial-1.2>
- **与本 skill 相关的内容**：
  1. 不训练模型，仅用提示复现目标个体的对话风格与“人格形象”。
  2. 提示由以下部分组合而成：**基本资料**（姓名、生日、居住地等）；**MBTI 类型**（用于捕捉句子结尾、写作风格等非内容特征；作者称 GPT-4 初步实验中仅指定 MBTI 就会显著改变生成文本）；**对 13 个预设问题的回答**（每题约 3 句）；**不典型/绝不会说的语句**（先用生成模型按画像生成 15 条候选，再由熟悉该对象的听者筛出“绝不会说”的句子）；**从回答中抽取的说话特征**（句尾表达、标点、节奏等）；最后要求模仿画像并以约 3 句回答。
  3. 实验：9 名被复现者、13 名人类评价者在“真人回答 vs ChatGPT 回答”中二选一。结果显示加入说话风格与回答示例（`+Response+Style`）比仅加回答（`+Response`）更能被判断为目标本人的回答；作者认为内容忠实度也受益。部分特征不突出的对象（论文中的 E、H）难以复现。
- **对应模式**：T5（few-shot 说话风格、反例语句、speaking style 抽取）。
- **局限**：2024 年 GPT-4 时代的小规模人类评测（9 个目标、13 个评价者）；目标与评价者来自同一实验室学生群体，熟悉度可能影响判断；效果依赖是否有高质量的示例与风格描述。迁移到新模型/新语言需重新验证，并注意示例隐私与授权。

---

<a id="s7"></a>
## [S7] Chameleons and Guardians: Unveiling the Divergence in Personality Plasticity and Cognitive Resistance across LLMs（PIF）

- **作者**：Jiaxin Wu, Jie Zhao, Huangxinrong, Cuihong Zhang, Xiuzhu Wu
- **出处**：Findings of the Association for Computational Linguistics: ACL 2026, pp. 4215–4238
- **链接**：<https://aclanthology.org/2026.findings-acl.205/> ｜ DOI: <https://doi.org/10.18653/v1/2026.findings-acl.205>
- **与本 skill 相关的内容**：
  1. 提出 **Personality Induction Framework (PIF)**：Generator Agent 把 MBTI 题目改写成语义等价但表达多样的情境化陈述；Judge Agent 校验质量并迭代改写，避免模型仅做表层 token 匹配；将改写陈述与目标人格对应的回答文本组合并打乱，形成诱导上下文；通过控制诱导上下文中目标回答的比例来调节强度。
  2. **显式角色指令效果有限**：论文报告传统人格上下文/显式角色指令（如 “You have a {xxx} personality”）整体效果差，尤其对 ISFP 等类型难以诱发。
  3. **模型分化**：多数西方模型（如 Gemini、Claude、GPT）像“变色龙”，可塑性高；多数东方模型（如 Qwen、DeepSeek、Kimi）像“守卫者”，表现出认知抵抗。
  4. **100% 极端强度反弹**：对 Guardian 模型，把诱导强度拉到极端（0 或 100）会触发 “Alignment Rebound”，输出反而朝目标相反方向移动。
- **对应模式**：T6（改写问卷诱导与中等强度原则）。
- **重要限制**：本 skill 的 `--pattern induction` 只是受 PIF 启发的 **单轮简化版（PIF-lite）**：不做多 Agent 改写-审核，不使用完整 60 题×多模型筛选，也不实现论文中基于回答频次的强度映射。它不能被视为 PIF 的复现；其效果需要自行做前后测。PIF 原文也指出人格诱导机制尚不明确，且因 Guardian 模型的认知约束，实验只覆盖有限的分数组合。不得将该技术用于绕过安全策略、欺骗或隐蔽操纵。

---

<a id="s8"></a>
## [S8] MADS: Multi-Agent Dialogue Simulation for Diverse Persuasion Data Generation

- **作者**：Mingjin Li, Yu Liu, Huayi Liu, Xiang Ye, Chao Jiang, Hongguang Zhang, Yu Ruan
- **出处**：Proceedings of EMNLP 2025: Industry Track, pp. 399–415
- **链接**：<https://aclanthology.org/2025.emnlp-industry.26/> ｜ DOI: <https://doi.org/10.18653/v1/2025.emnlp-industry.26> ｜ arXiv:2510.05124
- **与本 skill 相关的内容**：
  1. User Agent 的结构化用户画像中加入人格符号（Zodiac Signs、MBTI 类型）等，用于提升模拟用户行为与态度轨迹的多样性；提示示例：`Based on the commonly accepted and general {a random Zodiac Sign or MBTI type} personality traits, please characterize this person's personality and reflect it in the dialogue.`
  2. 论文报告加入 MBTI 等人格符号后，模拟对话的行为多样性/态度熵提升，并生成更多样的说服策略与训练数据；在真实营销场景中，用 MADS 数据提升小模型说服能力后，自然流量转化率提升 22.4%。
- **对应模式**：T4（角色/用户画像 + 人格符号用于**行为多样性模拟**）。
- **局限**：这是面向说服对话数据生成的工业论文，不是“人格准确性”或“任务正确率”的证据；“人格符号提升多样性”不能理解为“类型标签能准确模拟某类人”。用于用户模拟时应避免把 MBTI 标签当作真实个体差异的可靠替代。

---

<a id="s9"></a>
## [S9] Self-Assessment Tests are Unreliable Measures of LLM Personality

- **作者**：Akshat Gupta, Xiaoyang Song, Gopala Anumanchipalli
- **出处**：Proceedings of the 7th BlackboxNLP Workshop: Analyzing and Interpreting Neural Networks for NLP, 2024, pp. 301–314
- **链接**：<https://aclanthology.org/2024.blackboxnlp-1.20/> ｜ DOI: <https://doi.org/10.18653/v1/2024.blackboxnlp-1.20>
- **与本 skill 相关的内容**：
  1. **提示敏感性（prompt sensitivity）**：三种语义等价但呈现方式不同的自评问卷提示，会让同一模型得到显著不同的人格分数（多数设置下统计显著）。
  2. **选项顺序敏感性（option-order symmetry）**：改变多选选项顺序会改变分数，说明自评分数对格式不稳健。
  3. 在 ChatGPT 与三个 Llama2 模型上验证，结论是：为人类设计的自评人格问卷是 LLM 人格的**不可靠测量**。
- **对应模式**：T7（验证与前后测必须固定格式、打乱选项/题目顺序、多次重复并对比基线；不要把一次问卷分数当成真实人格）。
- **引用注意**：这并不否定“提示可以诱导可观察的行为差异”，而是否定“用自评问卷分数直接断言模型人格”。本 skill 的第一部分题库同样受此限制。

---

<a id="s10"></a>
## [S10] More Than Just Style: Benchmarking Personality Influence in Large Language Models（SPACE）

- **作者**：Yuhao Liu, Mengyu Wang, Xiao Chen, Lu Liu
- **出处**：arXiv:2611.12392，2026-11-09（37 页）
- **链接**：<https://arxiv.org/abs/2611.12392>
- **与本 skill 相关的内容**：
  1. 提出 **SPACE** 基准框架：受控评估协议 + 人格验证、能力评估与分层情境任务数据集，试图把“人格影响”与“能力变化”和“即时指令效应”分开。
  2. 结论：**提示可以改变生成风格**，但模型的内部人格倾向具有持久性，**不容易被相反指令覆盖**；这些底层倾向会对任务表现产生可观察影响。
- **对应模式**：T7（需要受控对比、能力与风格分离、反向指令测试）、T8（长期一致性和仅靠提示的局限）。
- **局限**：2026 年 11 月的预印本，尚未经过同行评审（截至本仓库核查日期）；具体结论应在自有模型上复现验证。

---

<a id="s11"></a>
## [S11] When “A Helpful Assistant” Is Not Really Helpful: Personas in System Prompts Do Not Improve Performances of Large Language Models

- **作者**：Mingqian Zheng, Jiaxin Pei, Lajanugen Logeswaran, Moontae Lee, David Jurgens
- **出处**：Findings of the Association for Computational Linguistics: EMNLP 2024, pp. 15126–15154
- **链接**：<https://aclanthology.org/2024.findings-emnlp.888/> ｜ DOI: <https://doi.org/10.18653/v1/2024.findings-emnlp.888>
- **与本 skill 相关的内容**：
  1. 整理 162 种角色（6 类人际关系、8 个专业领域），在 4 个主流 LLM 家族、2,410 个事实性问题上测试系统提示中的角色设定。
  2. 总体而言，加入角色设定相比无人格控制组**没有提升客观答题准确率**；角色性别、类型、领域会带来波动，但具体效果可能接近随机；自动挑选最佳角色也很困难。
- **对应模式**：T4 的反面证据与边界：角色/人格提示可能改变风格与自我呈现，但**不要承诺它能提高事实准确率**；若目标是任务正确率，应把人格提示与任务指令/CoT/验证流程分开评估。
- **局限**：任务限于事实性问答（2,410 题）；不能据此否定人格提示在写作风格、角色扮演、对话多样性或特定代码任务上的作用（如 [S4][S6][S8]）。

---

<a id="s12"></a>
## [S12] Persona-based One-shot MBTI Prompt Engineering

- **作者**：Yongjae Lee, Youngmin Ji, Yunsick Sung（이용재, 지영민, 성연식）
- **出处**：The Transactions of the Korea Information Processing Society (정보처리학회 논문지, KTSDE), 2025, 14(8): 608–616
- **链接**：<https://doi.org/10.3745/TKIPS.2025.14.8.608> ｜ KCI: <https://www.kci.go.kr/kciportal/ci/sereArticleSearch/ciSereArtiView.kci?sereArticleSearchBean.artiId=ART003234375>
- **与本 skill 相关的内容（摘要级）**：
  1. 针对对话式代理的风格中性或偏向特定 MBTI 类型的问题，提出用 **one-shot prompt engineering** 以少量提示示例体现 MBTI 风格。
  2. 系统包含“学习/校准”阶段（评估对话是否与代理人格及 MBTI 特征一致并校准）与“推理”阶段（选择优化后的 MBTI 提示），以维持上下文理解与一致人格。
- **对应模式**：T5（少样本 + 示例优化）、T8（评估—校准闭环）。
- **局限**：韩文期刊论文；本仓库仅核对了英文摘要与元数据，未复现其系统；具体提示结构、模型与实验细节以原文为准（获取全文可能受访问权限限制）。引用时不要把“摘要级结论”扩展为具体数值效果。

---

<a id="s13"></a>
## [S13] BlossomPsy: A User-Centric AI System for Adaptive and Engaging MBTI Personality Assessments（延伸阅读）

- **作者**：Bingjia Huang
- **出处**：arXiv:2607.06149（v2，2026-07-08）
- **链接**：<https://arxiv.org/abs/2607.06149>
- **说明**：该文关注的是面向用户的**自适应、互动式 MBTI 测评体验**，而不是人格提示词模板或人格诱导方法。本 skill **没有**把它的结论用于任何提示模式，仅在此记录为“测评产品/交互设计”方向的延伸阅读。若引用，请只用于测评体验或自适应测评讨论。

---

## 按模式索引

| 模式 | 主要来源 |
|---|---|
| [T0 极简类型标签](prompt-patterns.md#t0) | [S1]（三种风格之一）、[S7]（显式角色指令局限）、[S3] |
| [T1 明确行为指令](prompt-patterns.md#t1) | [S5]（Table 12 提示基线）、[S3]（显式角色描述）、[S10] |
| [T2 详细去标签画像](prompt-patterns.md#t2) | [S1]（style iii, Figure 8）、[S4]（详细描述优于标签） |
| [T3 详细带标签画像](prompt-patterns.md#t3) | [S1]（style ii / labeled profiles）、[S4]（Full Prompt +3.94%） |
| [T4 角色 + 人格](prompt-patterns.md#t4) | [S2]、[S4]、[S8]、[S11]（反面边界） |
| [T5 少样本说话风格](prompt-patterns.md#t5) | [S6]、[S12]、[S5]（few-shot 基线） |
| [T6 改写问卷诱导](prompt-patterns.md#t6) | [S7] |
| [T7 验证与前后测](prompt-patterns.md#t7) | [S9]、[S10]、[S5]、[S1] |
| [T8 长期稳定与持久化](prompt-patterns.md#t8) | [S5]、[S10]、[S1]、[S4]、[S12] |

## 引用本 skill 的第三方要求

1. **MiT 画像文件**：任何使用或再分发 `profiles_mbti_labeled_en.json`、`profiles_mbti_unlabeled_en.json` 或其衍生内容（包括 `type-prompts-zh.md` 中的参考要点）的工作，应保留 BSD 3-Clause 许可文本并引用 [S1] 的完整作者列表（见 [`MiT_LICENSE.txt`](MiT_LICENSE.txt)）。
2. **学术论文**：引用具体模式时请引用对应论文；论文文本本身未复制到本仓库。若复制论文中的表格、图片或大段原文，请另查其许可（ACL Anthology 自 2016 年起多数论文为 CC BY 4.0，但作者与第三方内容可能例外）。
3. **原创题库**：第一部分题库为本仓库原创，采用 MIT 许可；不要误称为官方 MBTI 或 16Personalities 量表。

---

> **水印 / Watermark**：本文件属于 `mbti-persona` skill，来源于 **GenggengSvan** 的 **MBTI_Repository**：<https://github.com/GenggengSvan/MBTI_Repository>。使用、复制、修改或再发布时请保留本水印、来源标注与仓库链接。
