"""Prepare one frozen public validation inventory after remote guard proof."""
import argparse
import hashlib
import json
from pathlib import Path
from guards import PUBLIC_INTAKE_AUTHORITY
from package_c4 import package


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--account', required=True)
    parser.add_argument('--guard-proof', required=True)
    parser.add_argument('--attempt',type=int,choices=[1,2],default=1)
    parser.add_argument('--layout-proof')
    args = parser.parse_args()
    proof_path = Path(args.guard_proof)
    assert proof_path.parent == Path('outputs/lanes/c4/provenance')
    proof = json.loads(proof_path.read_text())
    assert proof['all_pass'] and proof['private_verified'] and proof['phase'] == 'guard-test'
    for name in ['scripts/lanes/c4/guards.py', 'tests/lanes/c4/test_guards.py']:
        assert proof['source_hashes'][name] == hashlib.sha256(Path(name).read_bytes()).hexdigest()
    paths = [Path('scripts/lanes/c4')/name for name in ['guards.py', 'public_reproduction_intake_worker.py']]
    extra_inputs, kernels, layout = [], [], None
    if args.attempt == 2:
        prior_path = Path('outputs/lanes/c4/jobs/c4-msrbench-intake-r1/manifest.json')
        prior = json.loads(prior_path.read_text())
        assert prior['status'] == 'ERROR' and prior['end_utc']
        assert args.layout_proof
        layout_path = Path(args.layout_proof); layout_proof = json.loads(layout_path.read_text())
        assert layout_proof['all_pass'] and layout_proof['private_verified']
        result_path = Path(layout_proof['result_path']); result = json.loads(result_path.read_text())
        assert hashlib.sha256(result_path.read_bytes()).hexdigest() == layout_proof['result_sha256']
        assert result['status'] == 'COMPLETE_C4_PUBLIC_LAYOUT' and result['cohort_admission'] is False
        assert result['archive_sha256'] == PUBLIC_INTAKE_AUTHORITY['archive_sha256']
        assert result['parents'] == {'Vocals/target':250,'Vocals/mixture':3250}
        members_path = result_path.with_name('members.json')
        assert hashlib.sha256(members_path.read_bytes()).hexdigest() == result['members_sha256']
        layout = dict(kernel_ref=layout_proof['kernel_ref'],version=layout_proof['version'],
                      result_sha256=layout_proof['result_sha256'],members_sha256=result['members_sha256'])
        kernels = [layout['kernel_ref']]
        extra_inputs = [prior_path,layout_path,result_path,members_path]
    folder = package('c4-msrbench-intake-r'+str(args.attempt), args.account, {str(p):p.read_text() for p in paths},
                     dict(authority=PUBLIC_INTAKE_AUTHORITY,layout=layout),
                     [*paths, proof_path,*extra_inputs,Path('scripts/lanes/c4/prepare_public_reproduction_intake.py'),
                      Path('scripts/lanes/c4/package_c4.py'), Path('tests/lanes/c4/test_guards.py'),
                      Path('docs/lanes/c4/PUBLIC_REPRODUCTION_PLAN.md'),
                      Path('outputs/lanes/c4/provenance/reproduction_sources/vocals_archive_metadata.json')],
                     phase='public-reproduction-intake', authority=PUBLIC_INTAKE_AUTHORITY,
                     result_root='c4-msrbench-intake', entrypoint='public_reproduction_intake_worker',
                     gpu=False, internet=args.attempt == 1,kernels=kernels)
    path = folder/'manifest.json'
    manifest = json.loads(path.read_text())
    manifest['guard_proof'] = dict(path=str(proof_path), sha256=hashlib.sha256(proof_path.read_bytes()).hexdigest())
    manifest['collect_paths'] = ['c4-msrbench-intake/result.json', 'c4-msrbench-intake/cohort.json']
    manifest['attempt'] = args.attempt
    if args.attempt == 2:
        manifest['previous_failed_ref'] = prior['kernel_ref']
        manifest['layout'] = layout
        manifest['remedy'] = 'Exact verified Vocals/target directory; unchanged archive and full250 DT0 selection'
    path.write_text(json.dumps(manifest, indent=2)+'\n')


if __name__ == '__main__':
    main()
