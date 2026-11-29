"""Compare saved Issue #34 OA results to the verified human reference."""

import argparse
from collections import Counter
from pathlib import Path

from . import rewrite_freeze as f, rewrite_oa_freeze as freeze, rewrite_oa_score as scorer
from .judges import parse_openai
from .rewrite_generate import ARMS

DECISIONS = ('pass', 'revise')
PREDICTIONS = (*DECISIONS, 'unresolved')
TOKEN_FIELDS = ('input_tokens', 'output_tokens', 'total_tokens')


def verified_result(attempts, job):
    item = job['item_id']
    marker, path = (attempts / (item + suffix) for suffix in ('.started', '.json'))
    if not marker.exists() and not path.exists():
        return {'status': 'not_attempted', 'rating': None}
    identity = {'item_id': item, 'payload_sha256': job['payload_sha256']}
    if f.load(marker) != identity:
        raise ValueError('Recorded attempt differs from sealed candidate or request')
    if not path.exists():
        return {'status': 'attempt_interrupted', 'rating': None}
    result = f.load(path)
    if (any(result[k] != job[k] for k in (*identity, 'job_id', 'provider', 'request'))
            or result['requested_model'] != job['request']['model']):
        raise ValueError('Saved response is associated with a different OA request')
    raw = result.get('raw_response')
    if not isinstance(raw, dict):
        if result['status'] not in ('api_error', 'invalid_output') or result['rating'] is not None:
            raise ValueError('Saved rating lacks a replayable provider response')
        return result
    if result.get('returned_model') != raw.get('model') or result.get('usage') != raw.get('usage'):
        raise ValueError('Recorded model or usage differs from the provider response')
    try:
        outcome = parse_openai(raw)
    except (ValueError, KeyError, TypeError, AttributeError):
        outcome = {'status': 'invalid_output', 'rating': None}
    if any(result.get(k) != v for k, v in outcome.items()):
        raise ValueError('Logged OA outcome differs from the replayed response')
    return result


def matrix(rows):
    counts = Counter((row['human_oa'], row['automatic_oa']) for row in rows)
    confusion = {human: {model: counts[human, model] for model in PREDICTIONS}
                 for human in DECISIONS}
    resolved = sum(counts[h, m] for h in DECISIONS for m in DECISIONS)
    return {
        'confusion': confusion,
        'coverage': {'resolved': resolved, 'candidates': len(rows)},
        'agreement': {'matches': sum(counts[d, d] for d in DECISIONS), 'resolved': resolved,
                      'candidates': len(rows)},
        'false_approvals': {'count': counts['revise', 'pass'],
                            'human_revise': sum(confusion['revise'].values())},
        'false_rejections': {'count': counts['pass', 'revise'],
                             'human_pass': sum(confusion['pass'].values())},
    }


def compare(root, study, freeze_sha, run, out):
    jobs, spec = scorer.verified_jobs(root, study, freeze_sha)
    if f.load(run / 'dry-run.json') != scorer.run_manifest(root, freeze_sha, spec):
        raise ValueError('Run manifest does not match the verified OA requests')
    sealed = scorer.sealed_manifest(study, freeze_sha)
    reference_name = 'reference/human_oa.jsonl'
    reference_bytes = (study / reference_name).read_bytes()
    if f.sha(reference_bytes) != sealed['files_sha256'][reference_name]:
        raise ValueError('The corrected human OA reference changed')
    reference = f.decode_rows(reference_bytes)
    if ([row['item_id'] for row in reference] != [job['item_id'] for job in jobs]
            or Counter((row['arm'], row['human_oa']) for row in reference) != freeze.EXPECTED_REFERENCE):
        raise ValueError('The human OA reference does not match the scoring cohort')

    rows, inspection = [], []
    statuses, models, ratings, token_totals, token_coverage = (Counter() for _ in range(5))
    for job, human in zip(jobs, reference, strict=True):
        result = verified_result(run / 'attempts', job)
        rating, status = result['rating'], result['status']
        decision = 'unresolved'
        if status == 'ok':
            decision = 'pass' if rating >= spec['pass_minimum'] else 'revise'
            ratings[str(rating)] += 1
        row = {**human, 'automatic_oa': decision, 'rating': rating, 'status': status}
        rows.append(row)
        if decision != human['human_oa'] or human['human_oa'] == 'revise':
            inspection.append({**row, 'oa_reason': result.get('reason'),
                               'case_input': f.loads(job['request']['input'][0]['content'])})
        statuses[status] += 1
        if f.nonempty(result.get('returned_model')):
            models[result['returned_model']] += 1
        for field, value in (result.get('usage') or {}).items():
            if field in TOKEN_FIELDS and type(value) is int and value >= 0:
                token_totals[field] += value
                token_coverage[field] += 1

    aggregate = {
        'freeze_sha256': freeze_sha, 'requested_model': spec['requested_model'],
        'rubric_sha256': spec['rubric_sha256'], 'context_format': spec['context_format'],
        'pass_minimum': spec['pass_minimum'], 'returned_models': dict(models),
        'rating_counts': dict(ratings),
        'attempt_statuses': dict(statuses), 'overall': matrix(rows),
        'by_arm': {arm: matrix([row for row in rows if row['arm'] == arm]) for arm in ARMS},
        'observed_tokens': {field: {'total': token_totals[field], 'calls': token_coverage[field]}
                            for field in TOKEN_FIELDS},
    }
    out.mkdir(parents=True, mode=0o700)
    f.write(out / 'aggregate.json', aggregate)
    f.write_rows(out / 'inspection.jsonl', inspection)
    return aggregate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('study', 'run', 'out'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--freeze-sha256', required=True)
    args = parser.parse_args()
    try:
        study, run, out = map(f.private_path, (args.study, args.run, args.out))
        result = compare(f.ROOT, study, args.freeze_sha256, run, out)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f'Issue #34 comparison failed: {exc}\n')
    print(f"Verified comparison for {result['overall']['coverage']['candidates']} candidates.")


if __name__ == '__main__':
    main()
