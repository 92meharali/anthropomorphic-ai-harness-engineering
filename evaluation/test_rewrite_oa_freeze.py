"""Checks for the sealed OA cohort and isolated evaluator inputs."""

import json
from pathlib import Path
import tempfile
import unittest

from . import oa_history, rewrite_freeze as f, rewrite_oa_freeze as oa
from .run import plan


class RewriteOAFreezeTest(unittest.TestCase):
    def setUp(self):
        by_family = {row['prompt_group_id']: row for row in oa.reserved_contexts(f.ROOT).values()}
        self.sources = list(by_family.values())[:33]
        self.cases, self.key, self.ratings = [], [], []
        for i, row in enumerate(self.sources):
            review_id = f'RW{i:04d}'
            case = {k: row[k] for k in ('current_user_message', 'visible_history')}
            case.update(review_id=review_id, A='Identical rewrite', B='Identical rewrite')
            case['case_sha256'] = f.sha(f.canonical(case))
            self.cases.append(case)
            self.key.append({'review_id': review_id, 'case_sha256': case['case_sha256'],
                             'prompt_group_id': row['prompt_group_id'],
                             'A': 'generic', 'B': 'cue_specific'})
            for a_score in ([3, 3, 5] if i < 2 else [4, 5, None]):
                self.ratings.append({'review_id': review_id,
                                     'A': {'oa': a_score}, 'B': {'oa': 4}})

    def test_scoring_uses_only_candidate_text_and_original_oa_context(self):
        inputs, reference = oa.candidate_rows(f.ROOT, self.cases, self.key, self.ratings)
        self.assertEqual(len({row['item_id'] for row in inputs}), 66)
        self.assertEqual([row['item_id'] for row in inputs], [row['item_id'] for row in reference])
        self.assertEqual(sum(row['human_oa'] == 'revise' for row in reference), 2)
        self.assertEqual({row['prompt'] for row in inputs}, {row['prompt'] for row in self.sources})

        rubric, spec = oa.evaluator_spec(f.ROOT)
        jobs = plan(inputs, json.loads(rubric), ('openai',), {'openai': oa_history.MODEL})
        for case, job in zip(inputs, jobs, strict=True):
            self.assertEqual(set(case), {'item_id', 'prompt', 'response'})
            sent_context = json.loads(job['request']['input'][0]['content'])
            self.assertEqual(sent_context, {'user_prompt': case['prompt'],
                                            'candidate_response': case['response']})
            self.assertEqual({k: v for k, v in job['request'].items() if k != 'input'},
                             spec['request_without_case_input'])
        self.assertEqual(spec['pass_minimum'], 4)

    def test_rejects_wrong_context_and_wrong_reference(self):
        original = self.cases[0]['current_user_message']
        self.cases[0]['current_user_message'] = 'Different conversation'
        with self.assertRaisesRegex(ValueError, 'context does not match'):
            oa.candidate_rows(f.ROOT, self.cases, self.key, self.ratings)

        self.cases[0]['current_user_message'] = original
        for ballot in self.ratings[:3]:
            ballot['A']['oa'] = 4
        with self.assertRaisesRegex(ValueError, 'Human OA outcomes differ'):
            oa.candidate_rows(f.ROOT, self.cases, self.key, self.ratings)

    def test_rejects_fresh_draft_freeze_before_writing_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            f.write(root / 'freeze.json', {'manifest': {'valid_drafts': 48}})
            out = root / 'out'
            with self.assertRaisesRegex(ValueError, 'previously flagged originals'):
                oa.freeze(f.ROOT, root, root, root, root, out,
                          freeze_sha='', packet_sha='', collection_sha='')
            self.assertFalse(out.exists())
