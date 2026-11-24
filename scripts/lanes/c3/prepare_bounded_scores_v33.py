"""Add explicit bounded-session metadata without altering pinned worker bytes."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from guard_c3 import committed, guard


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('request')
    parser.add_argument('--name', required=True)
    parser.add_argument('--account', default='vanthinhh')
    parser.add_argument('--kind', choices=['main', 'vocal'], required=True)
    args = parser.parse_args()
    guard(args.account, args.account + '/sc203-' + args.name)
    request = Path(args.request)
    assert str(request).startswith('outputs/lanes/c3/') and '..' not in request.parts
    spec = json.loads(committed(request))
    budget = spec['gpu_budget']
    seconds = budget['server_timeout_seconds']
    assert type(seconds) is int and 0 < seconds <= 7200
    assert spec['profile'] == 'full' and budget['allocated_gpu_count'] == 2
    assert budget['reserved_gpu_hours'] >= seconds * 2 / 3600
    assert budget['failure_refund_allowed'] is False
    preparer = 'prepare_scores_v33.py' if args.kind == 'main' else 'prepare_vocal_v33.py'
    script = Path('scripts/lanes/c3/prepare_bounded_scores_v33.py')
    digest = hashlib.sha256(committed(script)).hexdigest()
    subprocess.run([sys.executable, '-B', 'scripts/lanes/c3/' + preparer, str(request),
                    '--name', args.name, '--account', args.account], check=True)
    folder = Path('outputs/lanes/c3/jobs') / args.name
    path = folder / 'manifest.json'
    manifest = json.loads(path.read_text())
    assert manifest['status'] == 'PREPARED'
    manifest['timeout_s'] = seconds
    manifest['gpu_budget'] = budget
    manifest['submission_requires_budget_authorization'] = True
    manifest['collect_paths'].append(str(Path(manifest['result_path']).parent / 'rows.jsonl'))
    manifest['inputs'].append(dict(ref=str(script), sha256=digest))
    manifest['source_hashes'][str(script)] = digest
    path.write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps(dict(package=args.name, timeout_s=seconds,
                          submission_authorized=budget['submission_authorized'],
                          numerical_worker_changes=False, partial_row_collection=True)))


if __name__ == '__main__':
    main()
