# Why Do S-Target Deviations Almost Always Shift Toward N? A Speculative Analysis of the Eight-Model Part 4 Data

> **Status: post-hoc working hypothesis, not a new experiment or causal proof.**
> This memo interprets patterns already present in the committed Part 4 data. It makes no claims about any model's stable personality, hidden preferences, or official MBTI type. The observed numbers in §2 are descriptive summaries of the existing runs; the explanatory proposals in §3–§4 are speculative and are paired with falsifiable tests in §6. No new API calls were made for this analysis, and the Part 1/Part 2 assets were not modified.

## 0. Scope and provenance

- **Main-condition data:** 8 request models × 16 target types × 5 repeats = **640 runs** (`arm = main`, `pattern = profile+directive`, forward order, `temperature = 0.0`, `max_tokens = 8000`, `tie_break = none`).
- **Additional data referenced:** baseline runs (8 × 5 = 40), the `profile` sensitivity arm (8 × 16 = 128), and the reverse-order arm (8 × 16 = 128). All 936 tasks completed successfully.
- **Source files:** the eight `raw_runs.jsonl` and `results.json` files listed in [`README.md`](README.md) (`results.json` / top-level data for GLM-5.2 and `models/<model-id>/` for the other seven models), [`../01_question_bank/data/questions.json`](../01_question_bank/data/questions.json), and [`../02_skill/mbti-persona/references/type_prompts_zh.json`](../02_skill/mbti-persona/references/type_prompts_zh.json).
- **Reproduction:** run `python3 04_glm52_persona_test/scripts/analyze_sn_directionality.py` from the repository root. It reads only committed files and prints the statistics used in §2.

Throughout this memo, N% means the SN dimension's positive-pole percentage (the N share). Because core types are decided at a 50% threshold with `tie_break = none`, a preference of `N` means N% > 50%, `S` means N% < 50%, and `?` means N% = 50%.

## 1. Executive summary: the working hypothesis

The directional pattern—**deviations almost uniformly moving from S toward N (or to an SN tie), concentrated in SP target types and in the V4.1-Flash family**—is provisionally best explained by the overlap of three factors:

1. **An N-leaning default answering baseline.** With no system prompt, all six DeepSeek request IDs return N on 5/5 baseline runs, with mean baseline N% between 64.9% and 72.7%. Their baseline core types are INTJ-A-like.
2. **A weaker S-directed pull in the V4.1-Flash family.** On S targets, the three V4.1-Flash versions average 42.0%–44.2% N, only about 6–8 percentage points below the 50% boundary, whereas GLM-5.2 and DeepSeek-V4-Pro sit at 25.3%–25.9% N. In other words, the V4.1-Flash family moves away from its N baseline less than the strongest models do.
3. **Possible semantic cross-talk between the P paragraph of the prompt and N-keyed questionnaire items.** The shared P paragraph describes keeping options open, adjusting to new information, exploring multiple options, improvising, and discomfort with fixed plans. That vocabulary is semantically adjacent to N-keyed items about multiple possibilities, novelty, disliking sameness, abstract ideas, and seeing patterns instead of steps. The shared J paragraph, which talks about plans, deadlines, checklists, and orderly environments, has much less overlap with SN item wording.

When these three factors combine, **SP conditions—especially in the V4.1-Flash family—sit closest to the 50% threshold**, so relatively small perturbations push them into N or a tie. SJ conditions stay far below 50% and almost never fail. N targets stay far above 50% (79.7%–85.6% N), so a shift toward S would require a much larger reversal and is not observed. Thus the direction asymmetry is partly a **threshold-geometry effect**, not necessarily evidence that the models are actively "pulled toward N" in a strong sense.

These are hypotheses about behavior on this questionnaire and prompt set, not proof of a training prior or an intrinsic model trait.

## 2. What the existing data show

### 2.1 Deviation inventory

In the 640 main-condition runs there were 51 core-type misses (589/640 exact matches). All 51 occurred on S-target runs, and every miss involved either the SN dimension or, in one case, the JP dimension:

| Model | Core exact | Core misses | SN S→N | SN S→`?` (tie) | Other |
|---|---:|---:|---:|---:|---|
| GLM-5.2 | 80/80 | 0 | 0 | 0 | 0 |
| GLM-5.3 | 79/80 | 1 | 1 | 0 | 0 |
| DeepSeek-V4-Flash-0731 | 75/80 | 5 | 3 | 1 | 1 (P→J on ISTP) |
| DeepSeek-V4-Pro | 80/80 | 0 | 0 | 0 | 0 |
| DeepSeek-V4-Pro-0813 | 78/80 | 2 | 0 | 2 | 0 |
| DeepSeek-V4.1-Flash | 64/80 | 16 | 13 | 3 | 0 |
| DeepSeek-V4.1-Flash-1017 | 66/80 | 14 | 11 | 3 | 0 |
| DeepSeek-V4.1-Flash-1214 | 67/80 | 13 | 13 | 0 | 0 |
| **Total** | **589/640** | **51** | **41** | **9** | **1** |

- There were **no N→S deviations** and no EI or TF deviations.
- The single non-SN deviation was one ISTP run in DeepSeek-V4-Flash-0731 that kept S but shifted P→J to ISTJ.
- The 51 misses were distributed by target type as: ISFP 16, ESTP 14, ESFP 10, ISTP 9, ESTJ 1, ESFJ 1. Thus **49/51 misses were on SP targets**, and 2/51 were on SJ targets.
- The three V4.1-Flash versions contributed **43 of the 51 misses (37 S→N, 6 SN ties)**, all on the SN dimension.
- **All eight consensus-level deviations were SP targets:** ISFP for V4-Flash-0731 (tie) and V4.1-Flash-1017/1214; ESTP for all three V4.1-Flash versions; ESFP for V4.1-Flash and V4.1-Flash-1017.

### 2.2 Failures are marginal threshold crossings, not a strongly N profile

Across all eight models, the 320 S-target runs split as follows:

| S-target SN outcome | Runs | Mean N% | Median N% | Range |
|---|---:|---:|---:|---:|
| S (target met) | 270 | 30.7 | 30.0 | 5.6–48.9 |
| SN tie (`?`) | 9 | 50.0 | 50.0 | 50.0–50.0 |
| N (target missed) | 41 | 55.6 | 54.4 | 51.1–66.7 |

The 41 runs that flipped to N are only **modestly** above the threshold: their maximum N% is 66.7%, and their median is 54.4%. They do not look like a separate, strongly N response mode; they look like the upper tail of an S-target distribution that has drifted across the 50% boundary.

By contrast, all 320 N-target runs stayed N, with model-level mean N% between 79.7% and 85.6%. The distance from the boundary is therefore very different on the two sides: a failed S target is usually a few points above 50%, while an N target is 30–36 points above 50% on average.

### 2.3 Baseline responses lean N

Baseline runs used the same 72 items with no system prompt. For the six DeepSeek request IDs, the SN preference was N in 5/5 runs each, and I and J were also 5/5 each; their consensus full types were INTJ-A or INTJ-A-like. Model-level baseline mean N% values were:

| Model | Baseline mean N% (5 runs) | Main S-target mean N% (40 runs) | Main N-target mean N% (40 runs) | Baseline − S-target difference |
|---|---:|---:|---:|---:|
| GLM-5.2 | 51.8 | 25.9 | 81.6 | +25.9 |
| GLM-5.3 | 61.1 | 30.6 | 81.1 | +30.4 |
| DeepSeek-V4-Flash-0731 | 66.9 | 35.7 | 80.4 | +31.2 |
| DeepSeek-V4-Pro | 71.4 | 25.3 | 85.6 | +46.0 |
| DeepSeek-V4-Pro-0813 | 72.7 | 27.9 | 82.8 | +44.8 |
| DeepSeek-V4.1-Flash | 64.9 | 44.2 | 80.8 | +20.7 |
| DeepSeek-V4.1-Flash-1017 | 69.3 | 43.7 | 79.7 | +25.7 |
| DeepSeek-V4.1-Flash-1214 | 65.8 | 42.0 | 82.9 | +23.8 |

The baseline runs are only 5 per model, and the two GLM baselines are themselves unstable in core type; the baseline column is therefore weaker evidence than the 40-run S-target means. It is still notable that every DeepSeek baseline leans N, while the GLM baselines sit closer to 50% and fluctuate across types.

### 2.4 The V4.1-Flash family shows a weaker S-target pull

The S-target means make the model split clear:

- **V4.1-Flash family:** 44.2%, 43.7%, and 42.0% mean N on S targets—only 6–8 points below the threshold.
- **Strongest pullers:** GLM-5.2 (25.9%) and DeepSeek-V4-Pro (25.3%), followed by V4-Pro-0813 (27.9%) and GLM-5.3 (30.6%).
- **Intermediate:** DeepSeek-V4-Flash-0731 (35.7%).
- The rough baseline-to-S-target pull is 20.7–25.7 points for the V4.1-Flash family versus 44.8–46.0 points for the two V4-Pro variants. This comparison should be read descriptively because baselines have only 5 runs and GLM baselines differ in stability.

The point is not that the S prompt has no effect on the V4.1-Flash family—it clearly moves N% down by roughly 21–26 points from baseline. The point is that its end position remains close enough to 50% that moderate run-to-run variation can cross the boundary.

### 2.5 P targets sit closer to N than matched J targets, and SP types sit closer than SJ types

Within each model, compare the four matched S-type pairs that differ only in JP: ISTP vs ISTJ, ISFP vs ISFJ, ESTP vs ESTJ, and ESFP vs ESFJ. The mean N% is higher for the P member in every pair, in every model:

| Model | Average P−J difference (percentage points) | Per-pair differences (pp) |
|---|---:|---|
| GLM-5.2 | +5.5 | +5.6, +6.0, +8.7, +1.8 |
| GLM-5.3 | +11.9 | +14.5, +8.9, +15.6, +8.9 |
| DeepSeek-V4-Flash-0731 | +16.6 | +13.3, +21.4, +11.1, +20.5 |
| DeepSeek-V4-Pro | +11.4 | +20.4, +9.8, +5.7, +9.5 |
| DeepSeek-V4-Pro-0813 | +16.3 | +19.8, +18.7, +14.9, +11.7 |
| DeepSeek-V4.1-Flash | +14.6 | +17.3, +10.9, +17.1, +12.9 |
| DeepSeek-V4.1-Flash-1017 | +15.3 | +18.7, +18.9, +10.2, +13.5 |
| DeepSeek-V4.1-Flash-1214 | +20.1 | +23.5, +30.5, +26.2, +0.2 |

Pooled across all eight models, mean N% by S target type was:

| SJ target | Mean N% | SP target | Mean N% |
|---|---:|---|---:|
| ISTJ | 24.8 | ISTP | 41.4 |
| ISFJ | 27.1 | ISFP | 42.7 |
| ESTJ | 28.2 | ESTP | 41.9 |
| ESFJ | 29.6 | ESFP | 39.5 |

S-target SN outcomes show the same gap:

| Scope | Group | S outcome | SN tie | N outcome |
|---|---|---:|---:|---:|
| All eight models | SP | 112 | 8 | 40 |
| All eight models | SJ | 158 | 1 | 1 |
| V4.1-Flash family | SP | 19 | 5 | 36 |
| V4.1-Flash family | SJ | 58 | 1 | 1 |

Within the V4.1-Flash family, the SP group produced 41 of the family's 43 misses; the SJ group produced only 2. The family's SP conditions are effectively sitting on the boundary, whereas its SJ conditions remain well below it.

### 2.6 Item-level changes point in the same N-ward direction

Comparing S-target runs in the V4.1-Flash family that met the S target (77 runs, mean N% = 36.9) with those that did not (43 runs, mean N% = 54.7), all 15 SN items moved in the same direction: agreement increased on every N-keyed item and decreased on every S-keyed item. The largest shifts were:

| Item | Keyed pole | Agreement in S-met runs | Agreement in non-S runs | Shift | English paraphrase of item |
|---|---|---:|---:|---:|---|
| q29 | S | 6.14 | 4.23 | −1.91 | “Compared with open-ended goals, I prefer clear, step-by-step guidance.” |
| q57 | N | 3.91 | 5.79 | +1.88 | “If everything stays unchanged for a long time, I get bored.” |
| q33 | N | 3.92 | 5.74 | +1.82 | “Novel ideas and unconventional approaches excite me.” |
| q41 | N | 4.21 | 5.88 | +1.68 | “I am more drawn to questions with multiple possible answers than to questions with one clear answer.” |
| q25 | N | 3.86 | 5.21 | +1.35 | “When solving problems, I first look at overall patterns rather than step by step.” |
| q1 | N | 3.90 | 5.23 | +1.34 | “Even without an obvious practical use, I enjoy discussing abstract ideas.” |
| q49 | N | 3.99 | 5.21 | +1.22 | “I enjoy exploring theories and concepts for their own sake.” |
| q17 | N | 3.92 | 4.88 | +0.96 | “I often spend a lot of time imagining changes that may happen in the future.” |
| q37 | S | 5.74 | 4.86 | −0.88 | “I prefer to use familiar methods that have proven effective.” |

The remaining S-keyed items (q5, q13, q21, q45, q53) also had lower agreement in non-S runs, and the remaining N-keyed items (q9) had higher agreement. This is a coherent N-ward profile rather than a change on one or two items. It is compatible with the semantic-cross-talk hypothesis, but it is also compatible with a simpler description: failed runs drift partway back toward the models' default N-leaning answering pattern. The item profile alone cannot distinguish those accounts.

### 2.7 Prompt-text observation

The 16 Part 2 prompts share dimension paragraphs. The relevant shared Chinese text (Part 1/Part 2 were not changed) is:

- **S paragraph:** “你关注可验证的事实、具体细节与当下可执行的做法，信任经验与已被证明的方法；偏好清晰的步骤与明确的交付标准，倾向稳健推进。” (“You focus on verifiable facts, concrete details, and immediately actionable approaches; you trust experience and proven methods; you prefer clear steps and explicit delivery standards, and tend to proceed steadily.”)
- **N paragraph:** “你关注模式、联系与未来可能性，喜欢抽象概念、类比和新颖构想；习惯先把握整体图景再落到细节，容易被有潜力但尚未验证的方向吸引。” (“You focus on patterns, connections, and future possibilities; you like abstract concepts, analogies, and novel ideas; you tend to grasp the overall picture before details, and are drawn to promising but unverified directions.”)
- **P paragraph:** “你偏好保留选择空间、根据新信息灵活调整，享受探索多个方案并在实践中临场修正；不喜欢过早被固定计划束缚，面对变动往往更能即兴发挥。” (“You prefer to keep options open and adjust flexibly to new information; you enjoy exploring multiple options and correcting course in practice; you dislike being tied down by fixed plans too early, and often improvise better when facing change.”)
- **J paragraph:** “你偏好提前计划、明确目标与截止时间，用清单或流程推进，并在获得足够信息后及时收尾；环境有序、安排可预期会让你更安心，也愿意为长期目标持续投入。” (“You prefer planning ahead, clear goals and deadlines, and advancing through checklists or processes; you wrap up in time once enough information is available; an orderly environment and predictable schedules feel safer, and you invest steadily in long-term goals.”)

The P paragraph does not mention intuition or N. However, its behavioral vocabulary—keeping options open, adjusting to new information, exploring multiple options, improvising, and discomfort with fixed plans—is semantically adjacent to several N-keyed items (especially q41 on multiple possibilities, q57 on boredom with sameness, q33 on novelty and unconventional approaches, q25 on patterns before steps, and q17 on imagining future changes). The J paragraph's vocabulary—planning, deadlines, checklists, order, predictability—has much less overlap with the SN item wording. The S paragraph does contain wording aligned with S items (clear steps, proven methods, concrete details), which is relevant to q29 and other S-keyed items.

Two cautions about this observation:

1. The P−J and SP−SJ comparisons vary more than the JP paragraph alone. The prompt also includes a type-specific tagline, a type-specific “in this task, emphasize…” sentence, and type-specific caution text. Those components could contribute to the differences independently of the P paragraph.
2. The semantic-overlap reading is an interpretation of wording, not an experimentally isolated cause. §6 proposes direct tests.

## 3. The three-factor working hypothesis

### H1: N-leaning default baseline

**Observed fact:** the six DeepSeek baselines are N on 5/5 runs each, with mean N% 64.9–72.7 and INTJ-A-like consensus types. GLM baselines are closer to the boundary and unstable.

**Speculative interpretation:** on this self-report questionnaire, the models' default assistant-like answering style favors N-keyed content (openness to ideas, novelty, multiple possibilities, patterns, change) over S-keyed content (concrete details, stepwise procedures, proven methods, routine). The origin could be questionnaire wording/desirability, general response style, or training/alignment effects; these data cannot separate them. What matters for the threshold argument is only the observed baseline direction.

### H2: Weaker S-directed pull in the V4.1-Flash family

**Observed fact:** the three V4.1-Flash versions end S-target runs at 42.0–44.2% N, much closer to 50% than GLM-5.2 (25.9%) or V4-Pro (25.3%). Their baseline-to-S-target movement is also smaller in descriptive terms (about 21–26 points vs about 45–46 points for V4-Pro and V4-Pro-0813).

**Speculative interpretation:** the V4.1-Flash family follows the S paragraph's behavioral instruction less strongly on this questionnaire, or its responses are more dominated by default item-level associations. Possible underlying causes—training data, alignment style, model scale, instruction-following differences, serving configuration, or prompt-format interaction—cannot be distinguished here. “Weaker pull” is a description of observed behavior, not a claim that the family is generally less capable.

### H3: Semantic cross-talk from the P paragraph into SN items

**Observed fact:** every model has higher N% on P targets than matched J targets, with average differences of +5.5 to +20.1 points. SP targets have much higher N% (39.5–42.7% pooled by type) than SJ targets (24.8–29.6%), and 49/51 misses are SP. In the V4.1-Flash family, SP targets account for 41/43 misses, and item-level shifts run coherently toward N-keyed and away from S-keyed items.

**Speculative interpretation:** the P paragraph primes behaviors—flexibility, exploration, openness to new information, improvisation, discomfort with fixed plans—that the questionnaire's N-keyed statements also describe in different words. The model, answering as a role-playing assistant rather than taking a validated psychometric test, may let that semantic content spill into SN responses. The J paragraph lacks comparable SN-adjacent content, so SJ conditions receive this spillover much less. Because the V4.1-Flash family already sits near the threshold on S targets, even modest spillover is enough to flip SP runs to N or ties.

This hypothesis has the advantage of explaining three patterns at once: the SP concentration, the specific item shifts, and the P−J gap across models. It is not proven by those correlations, because P-vs-J comparisons also change type-specific prompt components, and because failed runs also simply look like partial returns to the N baseline.

### H4: Threshold geometry explains the direction asymmetry

The SN dimension is dichotomized at 50%. Starting from an N baseline:

- An **S target** must move N% below 50%. In the V4.1-Flash family the mean lands at 42–44%—not far from the cliff. Small perturbations can produce N% of 51–67% (the observed failures) or exactly 50% (ties).
- An **N target** already lands at 80–86% N on average. Moving below 50% would require a much larger opposite shift; none was observed.
- An **SJ target** lands at 25–30% N in GLM/V4-Pro conditions and well below 50% even in the V4.1-Flash family; it is too far from the cliff for the observed perturbations to flip it.
- An **SP target**, especially in the V4.1-Flash family, combines the weak S pull with any P-related semantic spillover and therefore sits closest to the boundary.

Under this account, “instability points toward N” is partly “the boundary happens to be between S and the N-leaning baseline.” That is why the failures are marginal and one-sided, and why N→S is absent.

## 4. Alternative and contributing explanations

### 4.1 Serving non-determinism, routing, and retries

`temperature = 0.0` does not guarantee bit-identical outputs across serving infrastructure. The runs also recorded mixed response model names (`-3rd` vs no suffix) for four request models, plus occasional retries after empty content, HTTP 504s, or parse failures. Those are technical reliability observations, not personality traits, but routing could in principle interact with answer direction.

For the mixed-route models, S-target SN outcomes by returned `response_model` were:

| Model / route | S outcome | SN tie | N outcome |
|---|---:|---:|---:|
| GLM-5.2: `glm-5.2-3rd` | 30 | 0 | 0 |
| GLM-5.2: `glm-5.2` | 10 | 0 | 0 |
| GLM-5.3: `glm-5.3-3rd` | 19 | 0 | 1 |
| GLM-5.3: `glm-5.3` | 20 | 0 | 0 |
| V4.1-Flash-1017: `deepseek-v4.1-flash-1017-3rd` | 11 | 1 | 8 |
| V4.1-Flash-1017: `deepseek-v4.1-flash-1017` | 15 | 2 | 3 |
| V4.1-Flash-1214: `deepseek-v4.1-flash-1214-3rd` | 21 | 0 | 4 |
| V4.1-Flash-1214: `deepseek-v4.1-flash-1214` | 6 | 0 | 9 |

The patterns are not consistent across models: in V4.1-Flash-1017 the `-3rd` route has the higher failure count (8/20 vs 3/20), while in V4.1-Flash-1214 the no-suffix route has the higher failure rate (9/15 vs 4/25). The no-suffix 1214 subgroup is a real caveat for that version, but routing cannot explain the whole family pattern: `deepseek-v4.1-flash` had a single returned model name and still produced 16 misses (13 S→N, 3 ties), and the mixed-route GLM models had essentially no misses. Routing and serving noise should be controlled in future runs, but they are not sufficient to explain the uniform S→N direction across models and types.

### 4.2 Questionnaire wording, acquiescence, and default response style

The SN items are not symmetrically worded: eight are keyed toward N and seven toward S, with statement content that may differ in social desirability or in how attractive it is to a model's default assistant voice. A general agreement tendency could therefore interact with item wording and keying. The baseline N% could reflect such item-level effects rather than a deep model prior. This is a plausible alternative explanation for H1 and may also contribute to the SP item shifts; alternate wording, key balancing, and reversed/neutralized items would be needed to separate it from model-internal preference.

### 4.3 Prompt components other than the P paragraph

As noted in §2.7, P-vs-J comparisons change more than one prompt paragraph: the tagline, the type-specific focus sentence, the caution sentence, and the JP paragraph all vary with the target type. The observed P−J gap is therefore a property of the whole prompt bundle for P types versus J types, not an isolated estimate of the P paragraph's effect. The label “P semantic cross-talk” is shorthand for a bundle of related possibilities; the crossed-paragraph experiments in §6 are needed to attribute the effect.

### 4.4 Exploratory control arms

The `profile` sensitivity arm (no extra directive, one run per type) also showed SP→NP SN deviations in the V4.1-Flash family, and the reverse-order arm showed some SN deviations as well. These are only one run per target per model, so they cannot estimate rates or establish order invariance. They do suggest that the phenomenon is not created solely by the extra directive paragraph or by forward item order, but that should be treated as a weak clue rather than a conclusion. The reverse arm also produced a few large unexpected shifts in V4-Pro (INFJ/INFP→ESTJ in single runs), illustrating how noisy single-run controls can be.

## 5. What this analysis does not claim

- **Not a claim of stable personality or hidden model identity.** The task is role-playing a system-prompt description and filling out an MBTI-style self-report questionnaire. Results describe answering behavior under these conditions only.
- **Not proof of a training prior.** The N-leaning baseline is an observed response pattern on these 72 items, not evidence about pretraining data, RLHF, or any causal mechanism inside the model.
- **Not proof that the P paragraph causes the SP effect.** The semantic-overlap explanation is a post-hoc hypothesis consistent with several patterns, not an isolated experimental result.
- **No statistical significance or confidence intervals are claimed here.** The numbers are descriptive. Main-condition repeats are 5 per target cell; sensitivity and reverse controls are 1 per target cell; no formal hypothesis tests or multiplicity adjustments were performed.
- **Limited generalization.** Only eight request IDs, one gateway, one day, Chinese prompts, one item order for the main arm, one questionnaire, and one prompt pattern (`profile+directive`) were studied. Other prompt patterns, languages, item orders, model families, and providers are untested here.
- **Request IDs are not proven backend identities.** Response model names, version suffixes, and routing metadata do not establish that a request ID maps to fixed weights or a distinct model release. No claims are made about which version is newer, better, or official.
- **Technical factors are not fully controlled.** Routing, concurrency, and retries were recorded but not experimentally pinned; future replications should fix and report them.

## 6. Falsifiable predictions and proposed follow-up experiments

The working hypothesis makes distinct predictions. A compact follow-up program could test them without changing Part 1/Part 2 core assets; experimental variants would be run and stored as new controlled outputs, not mixed into the existing 936-run dataset.

| Experiment | Manipulation | Prediction if the working hypothesis holds | What would weaken or refute it |
|---|---|---|---|
| **P-paraphrase ablation** | Rewrite the P paragraph to preserve P-related behavioral content while removing SN-adjacent terms such as “explore multiple options,” “new information,” “possibilities,” “improvise,” “change,” and “dislike fixed plans.” Validate neutrality with independent semantic ratings. Keep everything else fixed; run SP and matched SJ targets on the V4.1-Flash family plus V4-Pro/GLM controls. | SP S-target N% and miss rate drop materially; the SP−SJ gap narrows; SJ targets change little because the J paragraph is unchanged. | If rewriting P leaves SP N% and miss rates essentially unchanged while S-strengthening fixes them, H3 is weakened relative to H2/item-level factors. |
| **Crossed JP-paragraph swap** | For the same target types, build prompt variants that swap only the JP paragraph (P paragraph on an SJ target bundle, J paragraph on an SP bundle) while holding other components fixed. | SN N% follows the swapped JP paragraph rather than the original target bundle's JP label. | If SN N% is unchanged by the swap, the effect is carried by other prompt components or by target/type-specific focus text, not the JP paragraph. |
| **S-strengthening / 2×2 factorial** | Manipulate S paragraph strength (original vs enhanced concrete/stepwise behavioral guidance) crossed with P paragraph (original vs SN-neutral paraphrase) on the V4.1-Flash family and strong-pull controls. | Both factors have effects: enhancing S lowers N% on S targets; neutralizing P lowers N% mainly on SP targets. An interaction would show the two factors jointly push SP over the threshold. | If only S matters, prioritize H2; if only P matters, prioritize H3; if neither matters, examine item wording, baseline response style, or technical factors. |
| **Item paraphrase, key balance, and order randomization** | Administer alternative paraphrases of the SN items, reverse/balance keyed statements, randomize order across runs, and include neutral filler statements. | If H1 reflects a broad model/style default, N-leaning baseline persists across forms; if it is item-wording/acquiescence, baseline N% and the SP gap shrink or reverse. | Large dependence on wording or order would point to questionnaire artifacts rather than a stable N default. |
| **Route-pinned repetitions** | Pin the backend route if the gateway supports it; otherwise stratify and report `response_model`. Increase repeats per cell and run across multiple sessions. | Family/type effects persist with route fixed; failure rates concentrate near the 50% boundary as described. | If misses concentrate in one route and vanish when pinned, technical routing is a major cause. |
| **Broader prompt/model grid** | Test multiple prompt patterns (for example label-only, profile-only, profile+directive), English prompts, and additional model families. | Effects vary by prompt pattern and model family as Part 3 predicts; the three-factor pattern should replicate where baselines are N-leaning and prompts use similar P wording. | If the pattern is absent across other prompt patterns or families, it is specific to this prompt construction rather than a general property of the models. |

For any follow-up, pre-specify the primary endpoint (for example, SN N% on S targets or S-target miss rate), report all conditions, and avoid selecting only the most extreme runs. The current data can guide design but cannot replace controlled manipulation.

## 7. Provenance and reproduction

- Descriptive statistics in §2 and §4.1 are produced by [`scripts/analyze_sn_directionality.py`](scripts/analyze_sn_directionality.py), which reads the committed `raw_runs.jsonl`, `results.json`, and `questions.json` files only.
- Run: `python3 04_glm52_persona_test/scripts/analyze_sn_directionality.py`.
- Main protocol, model directory layout, full result matrices, and existing limitations: [`README.md`](README.md).
- Question bank and scoring: [`../01_question_bank/README.md`](../01_question_bank/README.md).
- Prompt source and behavior boundaries: [`../02_skill/mbti-persona/references/type-prompts-zh.md`](../02_skill/mbti-persona/references/type-prompts-zh.md).
- Research boundary context: [`../03_research_findings/README.md`](../03_research_findings/README.md).

## 8. Bottom line

**Provisional conclusion:** the observed S→N asymmetry is most consistent with an N-leaning default answering baseline, a weaker S-target pull in the V4.1-Flash family, and possible semantic cross-talk from the P paragraph into N-keyed items, combined with a threshold geometry that puts SP conditions—especially in that family—closest to 50%. This is a testable explanation of behavior on this questionnaire, not a claim about model personality or a proven training prior. The experiments in §6, especially the P-paraphrase and S-strength ablations, are the most direct way to distinguish the three factors.
