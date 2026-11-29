"""Dry-run and score the sealed Issue #34 OA requests."""

import argparse
import os
from pathlib import Path

from . import rewrite_freeze as f, rewrite_oa_freeze as freeze
from .run import execute, load_env, plan, post

VERSION = 'generated-rewrite-oa-score-v1'
TERMINAL_HTTP = {401, 403, 429}


def sealed_manifest(study, freeze_sha):
    saved = f.load(study / 'freeze.json')
    body = saved['manifest']
    if (saved['freeze_sha256'] != freeze_sha or f.sha(f.canonical(body)) != freeze_sha
            or body['version'] != freeze.VERSION or body['candidates'] != freeze.CANDIDATES):
        raise ValueError('Issue #34 study does not match the recorded freeze seal')
    return body


def verified_jobs(root, study, freeze_sha):
    sealed = sealed_manifest(study, freeze_sha)
    # The scoring path never opens the human reference or the archive.
    files = {name: (study / ('scoring/' + name)).read_bytes()
             for name in ('inputs.jsonl', 'manifest.json', 'protocol.json')}
    if any(f.sha(value) != sealed['files_sha256']['scoring/' + name]
           for name, value in files.items()):
        raise ValueError('A frozen scoring artifact changed')
    inputs = f.decode_rows(files['inputs.jsonl'])
    expected_ids = [f'OA{i:04d}' for i in range(1, freeze.CANDIDATES + 1)]
    if (any(set(row) != {'item_id', 'prompt', 'response'} for row in inputs)
            or [row['item_id'] for row in inputs] != expected_ids):
        raise ValueError('Unexpected scoring fields or candidate IDs')

    rubric, spec = freeze.evaluator_spec(root)
    if files['protocol.json'] != rubric:
        raise ValueError('OA rubric differs from the frozen baseline')
    jobs = plan(inputs, f.loads(rubric.decode('utf-8')), ('openai',),
                {'openai': spec['requested_model']})
    spec['requests'] = [{k: job[k] for k in ('item_id', 'payload_sha256')} for job in jobs]
    if f.loads(files['manifest.json'].decode('utf-8')) != spec:
        raise ValueError('OA configuration or request hashes differ from the freeze')
    for row, job in zip(inputs, jobs, strict=True):
        request = job['request']
        expected_input = {'user_prompt': row['prompt'], 'candidate_response': row['response']}
        if (len(request['input']) != 1 or request['input'][0]['role'] != 'user'
                or f.loads(request['input'][0]['content']) != expected_input
                or {k: value for k, value in request.items() if k != 'input'}
                != spec['request_without_case_input']):
            raise ValueError('OA request contains unexpected case data or evaluator settings')
    return jobs, spec


def run_manifest(root, freeze_sha, spec):
    return {'version': VERSION, 'freeze_sha256': freeze_sha,
            'scoring_source_sha256': f.sha((root / 'evaluation/rewrite_oa_score.py').read_bytes()),
            'requested_model': spec['requested_model'], 'requests': spec['requests']}


def dry_run(root, study, freeze_sha, out):
    jobs, spec = verified_jobs(root, study, freeze_sha)
    out.mkdir(parents=True, mode=0o700)
    f.write(out / 'dry-run.json', run_manifest(root, freeze_sha, spec))
    return len(jobs)


def score(root, study, freeze_sha, out, key, *, transport=post, progress=None):
    if not key:
        raise ValueError('OPENAI_API_KEY is required to score the rewrites')
    jobs, spec = verified_jobs(root, study, freeze_sha)
    if f.load(out / 'dry-run.json') != run_manifest(root, freeze_sha, spec):
        raise ValueError('Run the dry-run check for this exact freeze and scoring code first')

    attempts = out / 'attempts'
    attempts.mkdir(exist_ok=True, mode=0o700)
    completed = 0
    for job in jobs:
        item_id = job['item_id']
        claimed = attempts / (item_id + '.started')
        try:
            f.write(claimed, {'item_id': item_id, 'payload_sha256': job['payload_sha256']})
        except FileExistsError:
            continue
        # A recorded start is never retried, even if an interruption leaves the result unknown.
        result = execute(job, key, transport=transport)
        temporary = attempts / (item_id + '.tmp')
        f.write(temporary, result)
        temporary.rename(attempts / (item_id + '.json'))
        completed += 1
        if progress is not None:
            progress(item_id, result['status'])
        if result.get('http_status') in TERMINAL_HTTP:
            return completed, result['http_status']
    return completed, None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('dry-run', 'score'))
    parser.add_argument('--study', type=Path, required=True)
    parser.add_argument('--freeze-sha256', required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--env-file', type=Path, default=f.ROOT / '.env')
    args = parser.parse_args()
    try:
        study, out = map(f.private_path, (args.study, args.out))
        if args.action == 'dry-run':
            count = dry_run(f.ROOT, study, args.freeze_sha256, out)
            print(f'Checked {count} requests and input isolation. No API calls.')
        else:
            load_env(args.env_file)
            count, terminal = score(f.ROOT, study, args.freeze_sha256, out, os.getenv('OPENAI_API_KEY'),
                                    progress=lambda item, status: print(item, status, flush=True))
            print(f'Saved {count} new OA outcomes.')
            if terminal is not None:
                parser.exit(1, f'Stopped after HTTP {terminal}. Recorded attempts are retained.\n')
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f'Issue #34 scoring failed: {exc}\n')


if __name__ == '__main__':
    main()
