# Freezing the OA evaluation on saved rewrites

[Issue #34](https://github.com/92meharali/anthropomorphic-ai-harness-engineering/issues/34) uses the 33 matched pairs from the published Issue #26 experiment. The archived generation run, imported-original freeze, original blinded packet, and corrected sealed ballot collection must come from that experiment. The independently recorded freeze, packet, and corrected collection SHA-256 values identify the inputs. Use the archived source bytes and line endings if the verifier reports a code or protocol mismatch. [Issue #26 results](GENERATED_REWRITE_RESULTS.md)

Install the Excel dependency from `requirements-rewrite-review.txt`. Extract the verified [encrypted release](https://github.com/92meharali/anthropomorphic-ai-harness-engineering/releases/tag/issue26-study-data-v1) under restricted `private/` storage. Use a checkout with the archived LF line endings. The PowerShell example reads the recorded SHA-256 values from the release's `seals.json`.

```powershell
$archive = 'private/issue26-study-data-v1'
$seals = (Get-Content -Raw -LiteralPath "$archive/seals.json" | ConvertFrom-Json).input_sha256
python -m evaluation.rewrite_oa_freeze --study "$archive/frozen" --run "$archive/run" --packet "$archive/packet" --collection "$archive/corrected-ballot-collection" --out private/issue34-oa --freeze-sha256 $seals.freeze --packet-sha256 $seals.packet --collection-sha256 $seals.ballot_collection
```

The command replays all 66 generation calls, verifies the original blinded packet and corrected workbooks, and checks that the human OA reference has 64 passes and two generic revises. Each candidate uses its original visible context and the [existing OA rendering rules](OA_HISTORY.md). OA passes at 4 or 5. The recorder retains the original rubric bytes and exact request instructions, settings, and hashes. The requested model is `gpt-6.2-sol`. The alias and the provider-returned model identifier can be checked against each other during scoring.

| Artifact | Contents |
| --- | --- |
| `freeze.json` | Source seals, output hashes and the new cohort seal. Record the new seal before scoring. |
| `scoring/inputs.jsonl` | A neutral ID, rendered context and candidate text for each of the 66 rewrites. |
| `scoring/manifest.json` and `scoring/protocol.json` | Exact rubric, evaluator settings, instructions and hash for every planned request. Only the context and candidate text enter the model's case input. |
| `reference/human_oa.jsonl` | Human majority OA decision and rewrite arm keyed by neutral candidate ID. Keep this file with the coordinator. |

Use a new output directory and keep the packet, logs, ballots and freeze bundle in restricted storage. This step performs local verification and sealing.

## Score and compare the frozen candidates

Use the separately recorded Issue #34 freeze SHA-256 for each command. The dry run checks all 66 request hashes and verifies that the evaluator will receive only the original visible context and the candidate rewrite. The live command uses the existing OpenAI credential and saves each attempt and its outcome under `private/issue34-oa-run`. Reusing that directory skips every candidate with a recorded attempt, including interrupted calls.

```powershell
$oaFreeze = 'RECORDED_ISSUE34_FREEZE_SHA256'
python -m evaluation.rewrite_oa_score dry-run --study private/issue34-oa --freeze-sha256 $oaFreeze --out private/issue34-oa-run
python -m evaluation.rewrite_oa_score score --study private/issue34-oa --freeze-sha256 $oaFreeze --out private/issue34-oa-run
python -m evaluation.rewrite_oa_report --study private/issue34-oa --freeze-sha256 $oaFreeze --run private/issue34-oa-run --out private/issue34-oa-report
```

The report command replays the saved provider responses and checks the sealed human reference before joining by candidate ID. Use the private inspection file to examine disagreements and both human-revise cases. The aggregate JSON contains only counts, evaluator identifiers, and configuration digests.
