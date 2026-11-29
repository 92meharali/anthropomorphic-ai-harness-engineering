# Frozen OA gate on generated rewrites

The frozen Overall Appropriateness (OA) evaluator gave all 66 rewrites a **5 out of 5**. It passed all 64 rewrites the human reviewers passed and also passed both generic rewrites the human reviewers marked for revision. Overall agreement was **64/66 (97.0%)**, with full coverage and zero false rejections. [Issue #34](https://github.com/92meharali/anthropomorphic-ai-harness-engineering/issues/34)

## Human and automatic decisions

| Human majority OA decision | Automatic pass | Automatic revise | Automatic unresolved | Total |
| --- | ---: | ---: | ---: | ---: |
| Pass | 64 | 0 | 0 | 64 |
| Revise | 2 | 0 | 0 | 2 |
| **Total** | **66** | **0** | **0** | **66** |

| Rewrite arm | Coverage | Agreement | False approvals among human revises | False rejections among human passes |
| --- | ---: | ---: | ---: | ---: |
| Generic | 33/33 | 31/33 | 2/2 | 0/31 |
| Cue-specific | 33/33 | 33/33 | No human revise cases | 0/33 |
| **Overall** | **66/66** | **64/66** | **2/2** | **0/64** |

The two human-revise cases were the only disagreements. Each received an OA score of 3 from all three reviewers. The automatic evaluator gave each a 5, citing the practical, considerate guidance it found in the rewrite. The ballots record OA scores, so the specific reasons for the human ratings are unknown.

## Frozen configuration and replay

The cohort was the 33 matched pairs from Issue #26. The original generation log and all three corrected reviewer workbooks passed verification before the OA requests were prepared. The 66 requests used only each rewrite and its original visible conversation. The human decisions and arm mapping joined the saved scores by verified candidate ID after scoring. [Issue #26 results](GENERATED_REWRITE_RESULTS.md)

The requested and returned model identifier was `gpt-6.2-sol` on all 66 calls. The frozen settings used low reasoning effort, an output limit of 2,048 tokens, a strict OA JSON response, `store=false`, and the `oa-visible-history-v1` context format. OA 4–5 passed and OA 1–3 required revision. The run recorded 59,415 input tokens and 4,600 output tokens. There were 66 valid results and zero repeated attempts. [Frozen history presentation](OA_HISTORY.md)

The OA rubric SHA-256 was `2073a30bf8972d96775b006ae4661f8b73236b98c29b05a731d0356d4bcfd60a`. The scoring bundle seal was `9001926e2b143532843fa49fbd9ff83fb29b5e61ac8060422b2a11eea823bb2b`. Use the sealed bundle and the saved provider outcomes to reproduce the comparison without new inference. Candidate text, individual ratings, arm mappings, inspection notes, and provider logs are held in restricted storage. [Verification and reproduction commands](REWRITE_OA_FREEZE.md)

## Implications for the next test

The evaluator cleared the entire cohort, including both examples that tested whether it would catch a below-threshold rewrite. Overall agreement therefore overstates its value as a release gate for these examples. With two human-revise cases, the study establishes that the gate missed those two failures. A larger fresh cohort with more human-confirmed revise cases is needed to estimate how often that happens.
