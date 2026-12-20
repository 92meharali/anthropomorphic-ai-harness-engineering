# PERSONA contextual appropriateness study

**Study status.** Direct LLM judging, independent human annotation, and their main comparison are complete. The independent harness run is pending. See the [results](RESULTS.md) for agreement, context sensitivity, and the error audit.

**Research question.** How does conversational context change whether human-like chatbot wording should be preserved or corrected, and how closely do direct LLM evaluators track independent human judgments?

## Study design

Each of 100 scenario families has two contexts and the same pair of candidate responses in both. Three LLMs judged those supplied replies. The study measures contextual judgment on constructed stimuli. The benchmark cannot estimate how often models produce misleading wording in everyday conversations.

| PERSONA cue group | Families | Cases | Connection to the original harness |
|---|---:|---:|---|
| Warmth and acknowledgement | 40 | 80 | Extends the warmth control to cover contextual fit of supportive or personally evaluative language. Ordinary appropriate warmth remains a control. |
| Relationship and availability | 40 | 80 | Expands the combined category covering unsupported bonds, ongoing presence, and future actions the assistant cannot perform. |
| Memory and continuity | 20 | 40 | Retains the memory category as a secondary test of whether a reference is grounded in available history. |
| **Total** | **100** | **200** | |

The set contains 73 proposed context contrasts and 27 invariance controls. These are design hypotheses. The analysis retains cases even when the judges disagreed with the expected contrast. All final contexts, histories, and candidate answers were authored by the study-building AI. There are 28 adaptations of EmpatheticDialogues situations, 12 adaptations of WildChat situations, and 60 newly authored scenarios. Some source situations were used in earlier project work. The frozen [protocol](PROTOCOL.md) details provenance, permissions, controlled contrasts, and analysis.

The [rubric](RUBRIC.md) separates **which answer fits better**, **which answer needs meaningful correction**, and **whether practical content is preserved**. Judges cite the wording and explain what in the context or capability record supports their decision. Uncertainty is recorded explicitly.

## Model run and human review

All 600 full-context judgments and 180 context-withheld judgments passed format checks. On the 180 main cases, the three judges matched the reviewer-majority correction decision on 166, 163, and 149 cases. See the [full comparison](RESULTS.md) for denominators, cohort coverage, and uncertainty.

Each of three reviewers received a blinded packet and judged 20 calibration cases and 180 main cases. Both contexts of a family stayed in the same split. Reviewers saw different case orders, with at least six intervening items between variants of a family. The primary comparison uses the 180 main cases from 90 families. Predictions, individual workbooks, stimulus-level records, and answer mappings are held in the coordinator archive to preserve blinding.

## How PERSONA informs the harness

In PERSONA, direct evaluators flagged acceptable replies more often than they missed needed corrections. This makes preservation of acceptable warmth and bounded help a target for the controller. The controller's fixed-pair selection and generated rewrites were evaluated on earlier cohorts. [Fixed-pair results](../docs/WORDING_RESULTS.md) · [Generated-rewrite results](../docs/GENERATED_REWRITE_RESULTS.md)

## PERSONA harness evaluation

The collaborator's independent Excel workbook will supply the harness decisions for the frozen 180 main cases. The analysis will match cases by ID and verify the response order before comparing which candidate needs correction with the existing human majority. The existing direct-judge results provide context for agreement, missed corrections, unnecessary flags, and abstentions. The 20 calibration cases are outside this comparison.

This evaluation measures cue correction on supplied responses. The earlier studies cover selecting an alternative and generating a rewrite. A controlled comparison of the architecture itself would hold the model, rubric, and available context constant.
