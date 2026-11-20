"""Package directory diagnosis from an exact failed intake, no archive transfer."""
import argparse
import json
from pathlib import Path
from guards import PUBLIC_INTAKE_AUTHORITY
from package_c4 import package, sha


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--account', required=True)
    parser.add_argument('--guard-proof', required=True)
    parser.add_argument('--attempt',type=int,choices=[1,2],default=1); args = parser.parse_args()
    prior_path = Path('outputs/lanes/c4/jobs/c4-msrbench-intake-r1/manifest.json')
    prior = json.loads(prior_path.read_text())
    assert prior['status'] == 'ERROR' and prior['end_utc'] and prior['private_verified']
    proof_path = Path(args.guard_proof); proof = json.loads(proof_path.read_text())
    assert proof['all_pass'] and proof['private_verified'] and proof['phase'] == 'guard-test'
    for name in ['scripts/lanes/c4/guards.py','tests/lanes/c4/test_guards.py']:
        assert proof['source_hashes'][name] == sha(name)
    paths = [Path('scripts/lanes/c4')/name for name in ['guards.py','public_archive_layout_worker.py']]
    extra_inputs = []
    if args.attempt == 2:
        rejected_path = Path('outputs/lanes/c4/jobs/c4-msrbench-layout-r1/manifest.json')
        rejected = json.loads(rejected_path.read_text())
        assert rejected['status'] == 'SUBMISSION_REJECTED' and rejected.get('failure_cause')
        extra_inputs.append(rejected_path)
    folder = package('c4-msrbench-layout-r'+str(args.attempt), args.account, {str(p):p.read_text() for p in paths},
                     dict(authority=PUBLIC_INTAKE_AUTHORITY, source_kernel=prior['kernel_ref'],
                          download_archive=args.attempt == 2),
                     [*paths, prior_path, proof_path,*extra_inputs,Path('tests/lanes/c4/test_guards.py'),
                      Path('scripts/lanes/c4/prepare_public_archive_layout.py'),
                      Path('scripts/lanes/c4/package_c4.py'), Path('docs/lanes/c4/PUBLIC_REPRODUCTION_PLAN.md')],
                     phase='public-reproduction-intake', authority=PUBLIC_INTAKE_AUTHORITY,
                     result_root='c4-msrbench-layout', entrypoint='public_archive_layout_worker',
                     kernels=[prior['kernel_ref']] if args.attempt == 1 else [],internet=args.attempt == 2)
    path = folder/'manifest.json'; manifest = json.loads(path.read_text())
    manifest['guard_proof'] = dict(path=str(proof_path), sha256=sha(proof_path))
    manifest['collect_paths'] = ['c4-msrbench-layout/result.json','c4-msrbench-layout/members.json']
    manifest['diagnostic_only'] = True
    manifest['attempt'] = args.attempt
    if args.attempt == 2:
        manifest['previous_rejected_ref'] = rejected['kernel_ref']
        manifest['remedy'] = 'Download exact public archive on Kaggle; failed kernel outputs cannot be mounted'
    path.write_text(json.dumps(manifest, indent=2)+'\n')
