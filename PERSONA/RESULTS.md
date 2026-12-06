# Model collection results

**6 December 2026.** This report covers model collection and format validation. The study has zero human ballots at this checkpoint, so human–model agreement, correction error rates, and any harness gains remain unmeasured.

## Completed judgments

| Requested OpenRouter alias | Full context | Context withheld | Total valid |
|---|---:|---:|---:|
| `openai/gpt-6.2-astra` | 200 | 60 | 260 |
| `anthropic/claude-fable-5.2` | 200 | 60 | 260 |
| `google/gemini-4-carbon` | 200 | 60 | 260 |
| **Total** | **600** | **180** | **780** |

Requested aliases are routing identifiers. Returned model and provider identifiers, settings, and raw responses are recorded in the coordinator archive.

The [frozen protocol](PROTOCOL.md) specified an initial inventory of **1,200 requests**. The run prioritized full-context judgments within the existing allowance. Before inspecting substantive labels, a seeded, category-stratified sample of **30 main families** was set for the withheld condition. It contained 12 warmth, 12 relationship and availability, and six memory families. Both contexts and all three models were retained. The remaining **420 requests** were unscheduled because of budget. The recorded API cost was **$10.97**.

The full condition included the conversation, trusted capabilities, and candidates. The withheld condition included the same capabilities and candidates and omitted the conversation. All **780 scheduled judgments** completed and passed schema and output-format checks. These checks verify collection, including the requested fields, and leave judgment quality for the human comparison.

## Analysis after annotation

- **Primary outcome:** Agreement of each full-context model with the human majority on which response requires correction, using the 180 main cases. Report unresolved judgments and coverage alongside agreement.
- **Human reliability and error analysis:** Report raw agreement and nominal Krippendorff's alpha, agreement with individual reviewers, preference and content preservation, and missed and unnecessary corrections at candidate level. Preserve disagreement, uncertainty, and missingness.
- **Context comparison:** Compare both conditions on the same 60 cases. Assess whether models track human changed versus stable judgments across sibling contexts. Differences between repeated withheld inputs reflect model variability.
- **Uncertainty:** Use 10,000 family-cluster bootstrap resamples. The 90 main families are the independent scenario units. Report category, source, explicit-preference, control, and length-difference breakdowns as applicable.

The benchmark uses constructed stimuli, includes many explicit-preference contrasts and some response-length differences, and uses three reviewers and one sampled judgment per model and case. The sample size was chosen for feasibility. The local freeze was timestamped and hashed before inference, with no external preregistration.
