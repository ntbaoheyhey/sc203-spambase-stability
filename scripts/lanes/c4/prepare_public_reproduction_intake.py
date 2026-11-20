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
    args = parser.parse_args()
    proof_path = Path(args.guard_proof)
    assert proof_path.parent == Path('outputs/lanes/c4/provenance')
    proof = json.loads(proof_path.read_text())
    assert proof['all_pass'] and proof['private_verified'] and proof['phase'] == 'guard-test'
    for name in ['scripts/lanes/c4/guards.py', 'tests/lanes/c4/test_guards.py']:
        assert proof['source_hashes'][name] == hashlib.sha256(Path(name).read_bytes()).hexdigest()
    paths = [Path('scripts/lanes/c4')/name for name in ['guards.py', 'public_reproduction_intake_worker.py']]
    folder = package('c4-msrbench-intake-r1', args.account, {str(p):p.read_text() for p in paths},
                     dict(authority=PUBLIC_INTAKE_AUTHORITY),
                     [*paths, proof_path, Path('scripts/lanes/c4/prepare_public_reproduction_intake.py'),
                      Path('scripts/lanes/c4/package_c4.py'), Path('tests/lanes/c4/test_guards.py'),
                      Path('docs/lanes/c4/PUBLIC_REPRODUCTION_PLAN.md'),
                      Path('outputs/lanes/c4/provenance/reproduction_sources/vocals_archive_metadata.json')],
                     phase='public-reproduction-intake', authority=PUBLIC_INTAKE_AUTHORITY,
                     result_root='c4-msrbench-intake', entrypoint='public_reproduction_intake_worker',
                     gpu=False, internet=True)
    path = folder/'manifest.json'
    manifest = json.loads(path.read_text())
    manifest['guard_proof'] = dict(path=str(proof_path), sha256=hashlib.sha256(proof_path.read_bytes()).hexdigest())
    manifest['collect_paths'] = ['c4-msrbench-intake/result.json', 'c4-msrbench-intake/cohort.json']
    path.write_text(json.dumps(manifest, indent=2)+'\n')


if __name__ == '__main__':
    main()
