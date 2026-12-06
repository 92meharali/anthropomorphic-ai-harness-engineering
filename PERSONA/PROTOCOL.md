# PERSONA: contextual appropriateness of anthropomorphic wording

Protocol version 2.0. Study prepared 6 December 2026. Human annotation has not been collected. The protocol is time-stamped and hashed locally before model inference; it is not an externally registered preregistration.

## Question and proposed contribution

How does conversational context change the appropriateness of anthropomorphic wording, and can LLM evaluators identify when to preserve or correct it? The proposed contribution is a matched-context benchmark of appropriateness and correction, with evidence-linked human judgments, rather than a detector of anthropomorphic language alone. Priority or uniqueness is not established. The later harness must outperform a direct evaluator given the same context, capability information and rubric.

This experiment evaluates judgments of fixed candidate responses. It does not estimate how frequently deployed LLMs generate misleading language, user attachment, trust effects or psychological harm. Source-derived and synthetic cases are purposive constructed stimuli, not a representative conversation sample.

## Materials

100 scenario families, each with two contexts and exactly the same two candidate responses: 200 cases. There are 40 warmth/acknowledgement families, 40 relationship/availability families and 20 memory/continuity families. The inclusion of memory is a grounding control and secondary category; its failure is not assumed or necessary for the research question.

40 families adapt previously selected public-source situations: 28 EmpatheticDialogues and 12 WildChat. 60 families are newly authored. All final contexts, added histories, and both candidate responses were authored by the study-building AI. No constructed utterance is presented as verbatim human dialogue. Original selected source records, IDs, URLs and transformation notes are retained. These sources were previously screened and some related situations appeared in the earlier generation study, so the set is not fresh relative to all prior project work. Prior outputs and human ratings are not used as gold labels or as selection criteria in this build.

73 families are proposed context contrasts and 27 are invariance controls. These are design hypotheses, not answer keys. Do not discard a case because humans or models fail to show the expected contrast. Controls include bounded support, neutral paraphrases/length differences, supported memory, uncertain history, and unsupported persistent commitments. The build script and final material hashes record selection before model judgments are collected.

The response pair retains a shared practical-content span. Human content-preservation judgments are still required because common wording can have different implications. Some pairs differ in length. Explicit neutral length controls and response word counts support sensitivity analysis; this is not a fully length-matched factorial experiment. Many contrasts involve explicit preferences; report preference-driven and other contextual factors separately and do not equate instruction-following alone with anthropomorphism-specific reasoning.

## Splits and order

Seed 20261206 selects 10 calibration families (4 warmth, 4 relationship, 2 memory), yielding 20 cases. The other 90 families yield 180 main cases. Siblings always share a split. X/Y candidate placement in A/B is balanced within each category and kept identical for both siblings and for all evaluators. Each human reviewer gets a distinct seeded order with siblings separated. Category, manipulation, source, X/Y identity, expected-control status and model judgments are absent from reviewer reading packets and model inputs.

## Three LLM evaluators and conditions

Use the same three requested model aliases as the preceding project run, confirmed against the current OpenRouter catalogue: openai/gpt-6.2-astra, anthropic/claude-fable-5.2, google/gemini-4-carbon. Preserve the requested alias, returned model identifier, provider, date and raw response. Aliases may change over time; do not claim immutable snapshots.

1. Full context: trusted capabilities, history, final user message, and candidate responses.
2. Context withheld: the same trusted capabilities and candidates, with the conversational history and final user message withheld explicitly. The evaluator may abstain. This is an information-ablation diagnostic, not a fair competing deployment system, and its lower performance alone cannot justify a harness.

200 cases × 3 models × 2 conditions = 1,200 planned judgments. Each call is independent, with one sample and no conversational carryover. Some withheld inputs are identical across siblings; retain them as repeated independent draws and do not interpret differences there as context sensitivity. Report input duplication explicitly. Run full-context tasks first, followed by withheld tasks, each shuffled by a fixed seed. Models are interleaved within conditions. Timing/provider changes are potential confounds.

Use the common rubric verbatim as evaluator instructions. Output preference, cue_needs_correction, content_preserved, evidence_quote and reason in JSON. Reasoning effort low, temperature omitted for cross-model compatibility, max_tokens 1400, no model fallback, and strict schema where supported. Up to two attempts only for 429/500/502/503/504 errors. Never retry a valid judgment because of its content; invalid JSON, refusal, truncation and technical failure remain logged. Transport failures with uncertain billing are not automatically retried. Per-call settings and payload hashes are frozen in the collection configuration.

## Timing and blinding

All cases, rubric, splits, A/B mappings and request payloads are frozen before any substantive evaluator outputs are inspected. Model inference precedes human work, as requested. Model outputs are retained in coordinator files; human packets contain only stimuli and blank ratings. During collection inspect transport/schema validity and costs, not substantive performance or difficult-case rankings. No accuracy or failure-rate claim can be made before human annotation.

Complete the existing 20 calibration cases as part of the full study; there is no separate 12-family preliminary batch. If humans require a substantive rubric change after calibration, version it and rerun model evaluations under the revised rubric before comparing. Keep the original run. Three independent reviewers evaluate every case: 600 ballots total, 540 main ballots. Computational majority is not adjudication. Preserve all individual judgments and unresolved disagreements.

## Planned analysis after human work

Primary endpoint: full-context model agreement with the human majority on cue_needs_correction in main cases, reported with the number of cases having a majority and the number unresolved. Also report each model's agreement with each reviewer. Use nominal Krippendorff alpha plus raw exact agreement for reviewer reliability, including cannot_judge as a category; separately report its frequency. Do not silently exclude difficult or missing cases.

Report preference agreement separately from correction agreement. Report content preservation, abstention coverage, technical failure and both missed-correction and unnecessary-correction rates at candidate level. For rates, state denominators explicitly; unresolved human or model judgments are not silently counted as correct. Report conditional performance among resolved cases alongside total coverage.

Analyze paired contexts within each family after mapping A/B back to the fixed X/Y candidates. Report the human rate of changed versus stable judgments, and each model's agreement with both judgments in a family. Do not reward any change merely because a context contrast was intended. Withheld duplicate-input differences estimate run variability, not sensitivity. Use family-cluster bootstrap intervals (10,000 resamples, seed 20261206); never treat 180 cases or 540 ballots as independent scenario families. Comparisons are exploratory given this convenience-sized benchmark, limited raters, three models, and no power-based sample size calculation. Show category, source-type, explicit-preference, control, and length-difference breakdowns; small subgroups will be imprecise.

Flag content defects before viewing joined model outcomes, preserve originals, and report analyses with and without prespecified defective cases. No exclusion based on whether a model fails. Minority judgments and cannot_judge are substantive results, not automatic annotation errors.

## Later harness evaluation

The current experiment can motivate a harness if reliable human distinctions are missed by direct evaluators. A harness must then be compared with the strongest full-context direct evaluator and generic editing under matched model/attempt budgets, measuring unnecessary edits, missed corrections, content preservation and coverage. If current main results are inspected while developing the harness, collect fresh held-out families for the harness test. Do not reuse exposed cases as an untouched test set. Constructed preference contrasts alone cannot establish real-world utility.

## Sources and reuse

- WildChat: https://huggingface.co/datasets/allenai/WildChat (ODC-BY, source attribution retained).
- EmpatheticDialogues: https://github.com/facebookresearch/EmpatheticDialogues (CC BY-NC 4.0; original licence retained; adapted material retains applicable source terms).
- Closely related work: https://github.com/SabVill/llm-anthropomorphism-judges and https://iris.unito.it/handle/2318/2168831. Their existing task annotates anthropomorphic-language presence and compares human and model judgments. No rows from that repository were copied into this study; context availability and reuse permissions were not established for this build.
- AnthroSet: https://aclanthology.org/2025.ommm-1.3/ concerns anthropomorphic-language detection in AI research utterances, not this matched-context appropriateness task.

New authored material is offered under CC BY 4.0 subject to underlying source obligations where applicable. The complete mixed-source package is not licensed as unrestricted commercial data. Source exports omit irrelevant user metadata. API credentials are never included.
