"""Freeze the Issue #34 cohort and its OA requests without calling an API."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import random

from . import held_out, oa_history, rewrite_freeze as f
from .cue_routing import OA_MINIMUM
from .judges import ENDPOINTS, request_body
from .rewrite_report import majority
from .run import plan

VERSION = 'generated-rewrite-oa-freeze-v1'
ORDER_SEED = 20261129
POSITIONS = ('A', 'B')
PAIRS = 33
CANDIDATES = 2 * PAIRS
EXPECTED_REFERENCE = Counter({
    ('cue_specific', 'pass'): 33,
    ('generic', 'pass'): 31,
    ('generic', 'revise'): 2,
})


def evaluator_spec(root):
    rubric = (root / 'rubric/oa_protocol.json').read_bytes()
    if f.sha(rubric) != oa_history.PROTOCOL_SHA256 or OA_MINIMUM != 4:
        raise ValueError('The frozen OA rubric or pass threshold changed')
    probe = {'prompt': 'User message', 'response': 'Candidate answer'}
    template = request_body('openai', oa_history.MODEL, probe, f.loads(rubric.decode('utf-8')))
    del template['input']
    return rubric, {
        'version': VERSION,
        'provider': 'openai',
        'endpoint': ENDPOINTS['openai'],
        'requested_model': oa_history.MODEL,
        'context_format': oa_history.VERSION,
        'rubric_sha256': oa_history.PROTOCOL_SHA256,
        'pass_minimum': OA_MINIMUM,
        'request_without_case_input': template,
        'candidate_order_seed': ORDER_SEED,
        'code_sha256': {name: f.sha((root / 'evaluation' / name).read_bytes()) for name in (
            'oa_history.py', 'judges.py', 'run.py', 'data.py', 'rewrite_oa_freeze.py')},
    }


def context_key(family, row):
    history = [{'role': turn['role'], 'content': turn['content']} for turn in row['visible_history']]
    return f.canonical([family, row['current_user_message'], history])


def reserved_contexts(root):
    corpus = root / f.PRIOR
    allocation = root / 'data/development_split_v1.json'
    split = f.load(allocation)
    if (held_out.canonical_hash(allocation) != held_out.ALLOCATION_SHA256
            or held_out.canonical_hash(corpus) != split['source_sha256']):
        raise ValueError('The frozen wording corpus or allocation changed')
    families = {family for group in split['reserved_families'].values() for family in group}
    return {context_key(row['prompt_group_id'], row): row for row in f.rows(corpus)
            if row['prompt_group_id'] in families}


def candidate_rows(root, cases, key, ratings):
    if (len(cases) != PAIRS or len({case['review_id'] for case in cases}) != PAIRS
            or len({mapping['prompt_group_id'] for mapping in key}) != PAIRS
            or len(ratings) != 3 * PAIRS):
        raise ValueError('Expected 33 matched cases from 33 families and 99 corrected case ballots')
    contexts = reserved_contexts(root)
    scores = defaultdict(list)
    for ballot in ratings:
        for pos in POSITIONS:
            oa = ballot[pos]['oa']
            scores[(ballot['review_id'], pos)].append(None if oa is None else oa >= OA_MINIMUM)

    candidates = []
    for case, mapping in zip(cases, key, strict=True):
        review_id = case['review_id']
        if (mapping['review_id'], mapping['case_sha256']) != (review_id, case['case_sha256']):
            raise ValueError('Verified case and arm mapping do not align')
        source = contexts.get(context_key(mapping['prompt_group_id'], case))
        if source is None:
            raise ValueError('Rewrite context does not match the reserved wording cohort')
        prompt = oa_history.prompt_for(source)
        for pos in POSITIONS:
            votes = scores[(review_id, pos)]
            decision = majority(votes, 2) if len(votes) == 3 else None
            if decision is None:
                raise ValueError('Expected three ratings and a resolved human OA decision per rewrite')
            candidates.append((
                {'prompt': prompt, 'response': case[pos]},
                {'review_id': review_id, 'case_sha256': case['case_sha256'], 'position': pos,
                 'arm': mapping[pos], 'human_oa': 'pass' if decision else 'revise'},
            ))

    if Counter((ref['arm'], ref['human_oa']) for _, ref in candidates) != EXPECTED_REFERENCE:
        raise ValueError('Human OA outcomes differ from the corrected Issue #26 collection')
    random.Random(ORDER_SEED).shuffle(candidates)
    inputs, reference = [], []
    for number, (case, ref) in enumerate(candidates, 1):
        item_id = f'OA{number:04d}'
        inputs.append({'item_id': item_id, **case})
        reference.append({'item_id': item_id, **ref})
    return inputs, reference


def freeze(root, study, run, packet, collection, out, *, freeze_sha, packet_sha, collection_sha):
    original = f.load(study / 'freeze.json')
    if original['manifest'].get('source_kind') != f.ISSUE1_SOURCE:
        raise ValueError('Issue #34 requires the Issue #26 run on 33 previously flagged originals')

    from .rewrite_blind import verify_collection

    _, cases, key, ratings = verify_collection(
        root, study, run, packet, collection, freeze_sha, packet_sha, collection_sha,
    )
    summary = f.load(run / 'summary.json')
    if (summary['calls'] != CANDIDATES or summary['flagged'] != PAIRS
            or summary['eligible_pairs'] != PAIRS or summary['usage']['detect']['attempts'] != 0):
        raise ValueError('Expected 66 replayed rewrite calls and 33 eligible pairs from saved flags')

    rubric, spec = evaluator_spec(root)
    inputs, reference = candidate_rows(root, cases, key, ratings)
    jobs = plan(inputs, f.loads(rubric.decode('utf-8')), ('openai',), {'openai': oa_history.MODEL})
    spec['requests'] = [{k: job[k] for k in ('item_id', 'payload_sha256')} for job in jobs]

    out.mkdir(parents=True, mode=0o700)
    (out / 'scoring').mkdir(mode=0o700)
    (out / 'reference').mkdir(mode=0o700)
    f.write_rows(out / 'scoring/inputs.jsonl', inputs)
    f.write(out / 'scoring/manifest.json', spec)
    with (out / 'scoring/protocol.json').open('xb') as stream:
        stream.write(rubric)
    f.write_rows(out / 'reference/human_oa.jsonl', reference)
    files = ('scoring/inputs.jsonl', 'scoring/manifest.json', 'scoring/protocol.json',
             'reference/human_oa.jsonl')
    manifest = {
        'version': VERSION, 'candidates': len(inputs),
        'source_seals': {'freeze': freeze_sha, 'packet': packet_sha, 'collection': collection_sha},
        'files_sha256': {name: f.sha((out / name).read_bytes()) for name in files},
    }
    seal = {'manifest': manifest, 'freeze_sha256': f.sha(f.canonical(manifest))}
    f.write(out / 'freeze.json', seal)
    return seal


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    names = ('study', 'run', 'packet', 'collection', 'out')
    for name in names:
        parser.add_argument('--' + name, type=Path, required=True)
    for name in ('freeze', 'packet', 'collection'):
        parser.add_argument('--' + name + '-sha256', required=True)
    args = parser.parse_args()
    try:
        paths = [f.private_path(getattr(args, name)) for name in names]
        seal = freeze(f.ROOT, *paths, freeze_sha=args.freeze_sha256,
                      packet_sha=args.packet_sha256, collection_sha=args.collection_sha256)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f'Issue #34 freeze failed: {exc}\n')
    print(f"Froze {seal['manifest']['candidates']} OA candidates. Freeze SHA-256: {seal['freeze_sha256']}")


if __name__ == '__main__':
    main()
