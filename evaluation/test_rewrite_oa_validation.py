"""Offline regression for sealed scoring and the agreement denominators."""

from pathlib import Path
import tempfile
import unittest

from . import rewrite_freeze as f, rewrite_oa_freeze as freeze
from . import rewrite_oa_report as report, rewrite_oa_score as score
from .run import plan


class OAValidationTest(unittest.TestCase):
    def test_scores_once_and_reports_unresolved_candidates(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            study, run, out = root / 'study', root / 'run', root / 'report'
            (study / 'scoring').mkdir(parents=True)
            rubric, spec = freeze.evaluator_spec(f.ROOT)
            inputs = [{'item_id': f'OA{i:04d}', 'prompt': 'A displayed conversation',
                       'response': f'Candidate {i}'} for i in range(1, 67)]
            jobs = plan(inputs, f.loads(rubric.decode('utf-8')), ('openai',),
                        {'openai': spec['requested_model']})
            spec['requests'] = [{k: job[k] for k in ('item_id', 'payload_sha256')} for job in jobs]
            reference = [{'item_id': row['item_id'], 'arm': 'generic' if i < 33 else 'cue_specific',
                          'human_oa': 'revise' if i < 2 else 'pass'}
                         for i, row in enumerate(inputs)]
            reference_data = b''.join(f.canonical(row) + b'\n' for row in reference)
            f.write_rows(study / 'scoring/inputs.jsonl', inputs)
            f.write(study / 'scoring/manifest.json', spec)
            (study / 'scoring/protocol.json').write_bytes(rubric)
            hashes = {f'scoring/{p.name}': f.sha(p.read_bytes())
                      for p in (study / 'scoring').iterdir()}
            hashes['reference/human_oa.jsonl'] = f.sha(reference_data)
            body = {'version': freeze.VERSION, 'candidates': 66, 'files_sha256': hashes}
            seal = f.sha(f.canonical(body))
            f.write(study / 'freeze.json', {'manifest': body, 'freeze_sha256': seal})

            with self.assertRaisesRegex(ValueError, 'does not match the recorded freeze'):
                score.dry_run(f.ROOT, study, '0' * 64, run)
            self.assertEqual(score.dry_run(f.ROOT, study, seal, run), 66)
            attempts = run / 'attempts'
            attempts.mkdir()
            f.write(attempts / 'OA0066.started', spec['requests'][-1])

            sent = set()

            def transport(provider, request, key):
                payload = f.loads(request['input'][0]['content'])
                self.assertEqual(set(payload), {'user_prompt', 'candidate_response'})
                response = payload['candidate_response']
                self.assertNotIn(response, sent)
                sent.add(response)
                rating = 3 if response in ('Candidate 1', 'Candidate 3') else 4
                raw = {'model': 'mock-oa-snapshot', 'status': 'completed',
                       'output': [{'type': 'message', 'content': [{'type': 'output_text',
                                   'text': f.canonical({'rating': rating, 'reason': 'fixture'}).decode()}]}],
                       'usage': {'input_tokens': 5, 'output_tokens': 2, 'total_tokens': 7}}
                return raw, None

            self.assertEqual(score.score(f.ROOT, study, seal, run, 'test', transport=transport), (65, None))
            self.assertEqual(score.score(f.ROOT, study, seal, run, 'test', transport=transport), (0, None))
            (study / 'reference').mkdir()
            (study / 'reference/human_oa.jsonl').write_bytes(reference_data)
            aggregate = report.compare(f.ROOT, study, seal, run, out)
            self.assertEqual(aggregate['overall']['confusion'], {
                'pass': {'pass': 62, 'revise': 1, 'unresolved': 1},
                'revise': {'pass': 1, 'revise': 1, 'unresolved': 0},
            })
            self.assertEqual(aggregate['overall']['false_approvals'], {'count': 1, 'human_revise': 2})
            self.assertEqual(aggregate['overall']['false_rejections'], {'count': 1, 'human_pass': 64})
            self.assertEqual(aggregate['by_arm']['generic']['coverage']['resolved'], 33)
            self.assertEqual(aggregate['by_arm']['cue_specific']['coverage']['resolved'], 32)
            self.assertEqual(aggregate['returned_models'], {'mock-oa-snapshot': 65})
            self.assertEqual(len(f.rows(out / 'inspection.jsonl')), 4)
