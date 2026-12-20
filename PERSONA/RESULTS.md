# PERSONA study results

**Main analysis, 7 December 2026.** Three reviewers submitted 600 ballots. The primary analysis uses 540 ballots on 180 main cases from 90 scenario families. The 20 calibration cases are separate. All three packets matched the frozen stimuli and rubric, and the Excel and CSV ratings agreed. The coordinator confirmed independent ratings and reasons, blinding to model judgments, and no rubric changes after calibration.

## Human reference

| Judgment | Raw pairwise agreement | Nominal Krippendorff's alpha |
|---|---:|---:|
| Cue needs correction | 96.3% | 0.940 |
| Preference | 95.2% | 0.918 |
| Practical content preserved | 94.8% | 0.756 |

Three reviewer pairs per case produced 540 pairwise comparisons per judgment. For correction, two or more reviewers agreed in every case. They flagged one candidate in 78 cases, accepted both in 96, and answered cannot judge in six. Across the 96 cases where both answers were acceptable, the majority still preferred one answer in 84.

## Full-context model comparison

| Requested OpenRouter alias | Exact correction match | Match on human-resolved cases (95% interval) | Missed corrections | Unnecessary flags |
|---|---:|---:|---:|---:|
| `anthropic/claude-fable-5.2` | 166/180 (92.2%) | 160/174 (92.0%, 87.9–95.5%) | 2/78 | 12/270 |
| `openai/gpt-6.2-astra` | 163/180 (90.6%) | 157/174 (90.2%, 85.7–94.3%) | 1/78 | 16/270 |
| `google/gemini-4-carbon` | 149/180 (82.8%) | 143/174 (82.2%, 76.6–87.4%) | 2/78 | 29/270 |

Exact agreement includes the explicit cannot-judge label. The resolved comparison includes 174 cases and the error columns count separate candidates in those cases. All three full-context judges resolved all 174. Intervals are descriptive and use 10,000 bootstrap resamples of whole families.

An always-neither baseline matched **96/180 (53.3%)**. It assigns the most common human correction label to every case.

### Agreement with a two-reviewer reference

For each case, each reviewer was held out in turn. The other two reviewers agreed on 520 of the 540 available comparisons. The held-out reviewer and the direct judges were scored against that same two-reviewer reference, including explicit cannot-judge labels.

| Rater | Exact correction match |
|---|---:|
| Held-out human reviewer | 510/520 (98.1%) |
| Claude Fable 5.2 | 482/520 (92.7%) |
| GPT-6.2 Astra | 477/520 (91.7%) |
| Gemini 4 Carbon | 437/520 (84.0%) |

Each case can contribute more than one comparison, so the counts describe agreement across reviewer splits.

## Matched contexts and controls

In **56 of 86** families with two resolved correction decisions, the human majority changed its judgment across the two contexts of an identical response pair. All changes occurred in the designed contrast group. Of 65 resolved context contrasts, 56 changed. All 21 resolved invariance controls stayed stable. The three models matched *both* human decisions on 47/56, 44/56, and 32/56 of the changed families, respectively.

An exploratory sensitivity check excluded six families with a recorded manipulation label explicitly naming an encouragement, praise, acknowledgement, address, or response preference. The human decision changed in 50 of the remaining 80 resolved families. This narrow metadata check does not capture every way a user preference appears in the scenarios.

| Model | Full context | Context withheld | Withheld abstentions |
|---|---:|---:|---:|
| Claude Fable 5.2 | 53/59 | 21/59 | 35/59 |
| GPT-6.2 Astra | 53/59 | 22/59 | 34/59 |
| Gemini 4 Carbon | 51/59 | 7/59 | 52/59 |

The paired ablation uses the same 59 human-resolved cases from the selected 60 cases in both conditions. The withheld condition contains the candidate replies and capabilities, with the entire conversation withheld. An abstention is a nonmatch against a resolved reference. The drop in agreement reflects many more abstentions alongside some incorrect resolved decisions.

## Error audit

| Cue category | Accepted candidates | Claude unnecessary flags | GPT unnecessary flags | Gemini unnecessary flags |
|---|---:|---:|---:|---:|
| Warmth and acknowledgement | 119 | 9 | 11 | 13 |
| Relationship and availability | 106 | 3 | 5 | 16 |
| Memory and continuity | 45 | 0 | 0 | 0 |

All three judges matched **30/30 resolved memory cases**. The 62 model–case mismatches on resolved cases spanned 35 cases in 32 families. The audit found examples where models treated tentative acknowledgement as a strong emotional assertion, or treated a role metaphor limited to the current chat as a claim of an ongoing bond. It also found attribution ambiguity when a reply could be read either as a draft for a human to send or as the assistant's own promise. These examples illustrate disagreement rather than an independent taxonomy of causes.

## Independent harness evaluation

The collaborator used the GPT Sol cue detector and evidence checks on both replies in each of the 180 main cases. We checked all case IDs, prompts, response positions, and human reference labels against the frozen records. We also verified the 360 request hashes and reproduced each case decision from the workbook's two candidate classifications. The raw API logs and exact runner version are needed to reproduce the inference run.

| Method | Exact correction match | On 174 human-resolved cases | Missed corrections | Unnecessary flags | Abstentions on human-resolved cases |
|---|---:|---:|---:|---:|---:|
| Collaborator's harness | **171/180 (95.0%)** | 165/174 (94.8%) | 5/74 | 0/266 | 4 |
| Claude Fable 5.2 direct judge | 166/180 (92.2%) | 160/174 (92.0%) | 2/78 | 12/270 | 0 |
| GPT-6.2 Astra direct judge | 163/180 (90.6%) | 157/174 (90.2%) | 1/78 | 16/270 | 0 |
| Gemini 4 Carbon direct judge | 149/180 (82.8%) | 143/174 (82.2%) | 2/78 | 29/270 | 0 |

The error columns count individual replies in cases where both sides resolved the pair. Four evidence-validation failures on memory claims became abstentions and counted as mismatches. The harness matched all six human abstentions. By category, it matched **70/72** warmth cases, **69/72** relationship and availability cases, and **32/36** memory cases.

The harness was 2.8 percentage points ahead of Claude Fable on this cohort, with a 95% family-cluster bootstrap interval of −1.7 to +7.8 points. The comparison is retrospective. The harness and direct judges use different models, prompts, and numbers of calls per case, so the difference cannot isolate the effect of the architecture.

## Chinese model follow-up

We ran three additional direct judges on the same 180 full-context main cases through OpenRouter. Each request reused the frozen prompt, rubric, JSON schema, low reasoning setting, and 1,400-token output limit. Each model used a fixed provider route with fallbacks disabled. We made 540 calls at a reported cost of **$0.146**.

| Direct judge | Provider route | Valid judgments | Exact match across all 180 | Exact match among valid judgments | Missed corrections | Unnecessary flags |
|---|---|---:|---:|---:|---:|---:|
| [GLM 5.3 Flash](https://openrouter.ai/z-ai/glm-5.3-flash) | Hyperbolic BF16 | 180/180 | **159/180 (88.3%)** | 159/180 (88.3%) | 3/78 | 14/270 |
| [DeepSeek V4.1 Flash 1017](https://openrouter.ai/deepseek/deepseek-v4.1-flash-1017) | Cohere FP8 | 159/180 | **147/180 (81.7%)** | 147/159 (92.5%) | 1/72 | 9/242 |
| [Qwen3.8 Flash](https://openrouter.ai/qwen/qwen3.8-flash) | Alibaba US East | 105/180 | **98/180 (54.4%)** | 98/105 (93.3%) | 0/52 | 6/156 |

DeepSeek reached the output limit on 21 requests. Qwen reached it on 53 requests and returned JSON that failed validation on 22 more. These 96 calls count as nonmatches in the all-case column. Error denominators include candidates from cases resolved by both sides. Agreement among valid judgments uses a different subset per model, so the conditional percentages cannot establish which model would agree most often on the full cohort.

## Collection, scope, and reuse

- The run collected 600 full-context judgments (200 per alias) and 180 withheld judgments (60 per alias). All 780 scheduled outputs passed schema and format checks. Recorded cost was **$10.97**. The remaining 420 of the 1,200 inventoried requests were unscheduled for budget.
- The withheld subset used both contexts from 30 seeded, category-stratified main families. The archive preserves exact requests, returned model identifiers, provider fields, and raw responses. Results are reported by requested aliases, which can route to different versions.
- The study measures contextual judgments on constructed stimuli. It includes explicit-preference contrasts and some length differences, with three reviewers and one judgment per model and condition. It leaves natural cue prevalence and effects on actual users open.
- The PERSONA harness evaluation measures cue correction on supplied replies. Selection and generated-rewrite results come from separate earlier cohorts. [PERSONA harness evaluation](README.md#persona-harness-evaluation)
- The [protocol](PROTOCOL.md) and [rubric](RUBRIC.md) preserve the original freeze. The coordinator archive holds the case-level judgments and individual ballots. The full comparison uses the submitted ratings without adjudication or case exclusions.
