# 第三方组件、许可与致谢（Third-Party Notices）

本仓库的**原创内容**（第一部分 72 题题库、第二部分中文提示词、第三部分研究结果汇编与论文卡、文档、脚本与测试）采用仓库根目录 [`LICENSE`](LICENSE) 中的 MIT 许可，© 2026 MBTI_Repository Contributors。

下列第三方组件、数据与文献另行适用其自身许可与引用要求。

## 1. 总览

| 组件 | 本仓库中的文件 | 来源 | 许可 / 版权 | 合规措施 |
|---|---|---|---|---|
| MiT 16 型英文画像（带标签） | `02_skill/mbti-persona/references/profiles_mbti_labeled_en.json` | `spcl/MBTI-in-Thoughts` → `priming/priming_mbti.json`（Besta et al., 2025） | BSD 3-Clause，© 2025 ETH Zurich | 原样复制、仅重命名；保留许可全文、版权声明与指定引用；见下文第 2 节 |
| MiT 16 型英文画像（去标签） | `02_skill/mbti-persona/references/profiles_mbti_unlabeled_en.json` | `spcl/MBTI-in-Thoughts` → `priming/priming_without_mention_of_mbti.json`（Besta et al., 2025） | BSD 3-Clause，© 2025 ETH Zurich | 同上 |
| MiT 许可原文 | `02_skill/mbti-persona/references/MiT_LICENSE.txt` | `spcl/MBTI-in-Thoughts` → `LICENSE` | BSD 3-Clause，© 2025 ETH Zurich | 与上游文件逐字节一致 |
| 第三部分研究结果汇编 | `03_research_findings/`（含 `README.md`、三份专题文档、`papers/S1.md`–`S13.md`、`findings.json` 与测试） | 原创中文综合，依据 `[S1]`–`[S13]` | MIT（本仓库原创内容）；论文仅引用 | 逐条标注来源、证据级别与适用边界；不复制论文正文、表格或图片；`[S12]` 仅摘要、`[S13]` 仅延伸阅读；见 1.2 与第 3 节 |
| 学术论文（引用） | 文档中的 `[S1]`–`[S13]` 引用与链接 | ACL Anthology / arXiv / AAAI / KCI | 各论文自身许可（未在本仓库再分发） | 仅引用元数据与结论；不复制论文正文、表格或图片；见第 3 节 |
| 16Personalities / NERIS / MBTI 名称与题库 | **未包含** | — | 各自权利人所有 | 本仓库未复制其题目或量表文本；见第 4 节 |

> 说明：本文件是工程合规记录，不构成法律意见。如需商用或再分发，请自行核对上游与论文的许可条款。

### 1.1 第二部分提示词来源分层速览

| 资产 | 来源类型 | 具体来源 |
|---|---|---|
| `02_skill/mbti-persona/references/profiles_mbti_*_en.json`、`MiT_LICENSE.txt` | **原文逐字节复用**（本仓库唯一直接复用的外部文本） | Besta et al. (2025), MiT `[S1]`，BSD-3-Clause，© 2025 ETH Zurich；见下文第 2 节 |
| `02_skill/mbti-persona/references/type-prompts-zh.md`、`type_prompts_zh.json` 的 16 条中文提示词 | **本仓库原创撰写** | MBTI_Repository Contributors (2026)，MIT；设计依据 `[S1][S4][S5][S7]`，行为边界依据 `[S5][S10][S11]`；**不是**论文原文，也不是 MiT 英文画像的翻译 |
| `02_skill/mbti-persona/references/prompt-patterns.md` 的 T0–T8 模式与模板 | **多篇文献综合 + 原创改写** | `[S1]`–`[S12]`，每条模式内标注对应 `[S#]`；`[S13]` 仅延伸阅读，不作为模板依据 |
| `02_skill/mbti-persona/scripts/*` 与 `tests/test_skill.py` | **原创代码与测试** | MBTI_Repository Contributors (2026)，MIT |

逐项标注见 `type_prompts_zh.json` 的 `meta.attribution` / `types.<CODE>.source_note`、`type-prompts-zh.md` 文件头与各类型条目，以及 `02_skill/mbti-persona/SKILL.md` 第 9.1 节。

### 1.2 第三部分研究综合的来源分层速览

| 资产 | 来源类型 | 具体来源 |
|---|---|---|
| `03_research_findings/` 的领域矩阵、提示控制矩阵、方法学说明、速查表与 13 张论文卡（`papers/S1.md`–`S13.md`） | **多篇文献综合 + 原创改写**（原创中文综合） | `[S1]`–`[S13]`；每条结论和数值标注 `[S#]`，题录与链接统一指向 [`02_skill/mbti-persona/references/sources.md`](02_skill/mbti-persona/references/sources.md) 的 `#s1`–`#s13`；论文正文、表格与图片未再分发 |
| `03_research_findings/findings.json` 与 `tests/test_findings.py` | **原创工程实现 / 数据与测试** | MBTI_Repository Contributors (2026)，MIT；结构化索引与自动化边界测试 |
| `[S12]` Persona-based One-shot MBTI Prompt Engineering | 摘要级来源 | 仅核对题录与摘要；不引用未见于摘要的数值或实验细节，不进入提示控制或领域证据矩阵 |
| `[S13]` BlossomPsy | 延伸阅读（测评系统，非提示控制证据） | 仅用于测评系统与交互设计讨论；不进入提示控制矩阵，不作为领域证据、能力排名或提示词模板依据 |

分层规则、逐篇边界与引用要求见 [`03_research_findings/README.md`](03_research_findings/README.md#6-来源原创性与许可) 与 [`03_research_findings/methodology-and-limitations.md`](03_research_findings/methodology-and-limitations.md)。

## 2. MiT（MBTI-in-Thoughts）——BSD 3-Clause

- **上游仓库**：<https://github.com/spcl/MBTI-in-Thoughts>
- **论文**：Maciej Besta et al. (2025), *Psychologically Enhanced AI Agents*, arXiv:2509.04343，<https://arxiv.org/abs/2509.04343>
- **上游许可文件**：<https://github.com/spcl/MBTI-in-Thoughts/blob/main/LICENSE>
- **本仓库复用的文件**（均与上游文件内容逐字节一致，仅重命名）：
  - `02_skill/mbti-persona/references/profiles_mbti_labeled_en.json` ← `priming/priming_mbti.json`（SHA-256 `24942a79c4b147d42169ee3827f1b1e7b1fa36b5af37b1909daa67d2e24ac68b`）
  - `02_skill/mbti-persona/references/profiles_mbti_unlabeled_en.json` ← `priming/priming_without_mention_of_mbti.json`（SHA-256 `3018d73190fb50d739a00192436a665db262359f5a5b266240d8bb497a5411cf`）
  - `02_skill/mbti-persona/references/MiT_LICENSE.txt` ← `LICENSE`
- **内容说明**：两个 JSON 各包含 16 个类型键（`ISTJ`…`ENTJ`）以及上游原生的 `EXPERT`、`NONE` 两个额外键；本仓库未修改任何画像文本，也未使用后两个键。中文 16 型提示词（`type-prompts-zh.md` / `type_prompts_zh.json`）是本仓库原创编写的去标签提示词，参考了 MiT 的画像思路并已注明致谢，**不是** MiT 英文画像的逐字翻译。
- **未包含的 MiT 内容**：本仓库未复制 MiT 的代码、测试脚本、`mbti_test.csv` 题目文本或论文正文。`01_question_bank` 的 72 题为本仓库原创（调研记录见 [`01_question_bank/SOURCES.md`](01_question_bank/SOURCES.md)）。

### 2.1 许可全文与引用要求（`MiT_LICENSE.txt` 原文）

```text
Copyright (c) 2025 ETH Zurich.
                   All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are
met:

- Redistributions of source code must retain the above copyright
  notice, this list of conditions and the following disclaimer.

- Redistributions in binary form must reproduce the above copyright
  notice, this list of conditions and the following disclaimer listed
  in this license in the documentation and/or other materials
  provided with the distribution.

- Neither the name of the copyright holders nor the names of its
  contributors may be used to endorse or promote products derived from
  this software without specific prior written permission.

The copyright holders provide no reassurances that the source code
provided does not infringe any patent, copyright, or any other
intellectual property rights of third parties.  The copyright holders
disclaim any liability to any recipient for claims brought against
recipient by any third party for infringement of that parties
intellectual property rights.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
"AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT
OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY
THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
(INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

Citation
========

Any published work which uses this software should include the
following citation:

----------------------------------------------------------------------
Maciej Besta, Shriram Chandran, Robert Gerstenberger, Mathis Lindner,
Marcin Chrapek, Sebastian Hermann Martschat, Taraneh Ghandi, Patrick
Iff, Hubert Niewiadomski, Piotr Nyczyk, Jürgen Müller, Torsten Hoefler
(2025): Psychologically Enhanced AI Agents. In: arXiv preprint
arXiv:2509.04343
----------------------------------------------------------------------
```

使用或再分发上述 MiT 画像文件及其衍生内容时，请保留本许可文本与版权声明，并附上以上引用。

## 3. 引用论文与来源

`02_skill/mbti-persona/references/sources.md` 列出了 `[S1]`–`[S13]` 的完整题录、链接与核查说明。第三部分 [`03_research_findings/`](03_research_findings/README.md) 是对这些文献的**原创中文综合**，逐条标注证据级别、数值条件与适用边界；其中 `[S12]` 仅摘要级、`[S13]` 仅延伸阅读。论文文本、图表**未**复制到本仓库；本仓库只引用其公开元数据、摘要与结论，并标注了适用边界。若你要复制论文中的表格、图片或大段原文，请另行核对对应出版方与作者的许可。

## 4. 商标与非关联声明

- MBTI、Myers-Briggs、Myers-Briggs Type Indicator 是 The Myers-Briggs Foundation 的商标（在美国及其他司法辖区）；16Personalities 与 NERIS 相关名称与内容归其各自权利人所有。
- 本仓库是独立的开源教育/研究项目，**与 The Myers-Briggs Company、Myers & Briggs Foundation、NERIS、16Personalities 及 MiT 作者团队均无关联，也未获其赞助或背书**。
- 第一部分题库是原创的 **MBTI 风格（MBTI-style）** 自评工具，不是官方 MBTI 测评或 16Personalities 测试，不应用于临床诊断、招聘筛选或其他高风险决策。
