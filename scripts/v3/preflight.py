"""Read-only v3 readiness audit. Never loads audio, fits a gate or claims test."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import torch
from msr_lab.provenance import run_directory, sha256, write_json
from msr_lab.study import readiness


def audit(root=Path('.')):
    config = json.loads((root/'configs/research_v3.json').read_text())
    rows = []
    def add(key, status, reason):
        rows.append({'id': key, 'status': status, 'reason': reason})
    protocol = subprocess.run(['git', 'log', '-1', '--format=%H', '--', 'configs/research_v3.json'], cwd=root, text=True, capture_output=True)
    unchanged = subprocess.run(['git', 'diff', '--quiet', 'HEAD', '--', 'docs/PREREGISTRATION.md', 'configs/research_v3.json'], cwd=root).returncode == 0
    family_ok = config['family_size'] == len(config['stems'])*len(config['separators'])*len(config['family']) == 16
    add('protocol', 'PASS' if protocol.stdout.strip() and unchanged and family_ok else 'FAIL',
        f'Committed protocol/config unchanged={unchanged}; family16={family_ok}; commit={protocol.stdout.strip()}')
    rows.extend(readiness(root, config)['checks'])
    add('gpu', 'PASS' if torch.cuda.is_available() else 'BLOCKED',
        f'CUDA available={torch.cuda.is_available()}; MPS is not CUDA')
    add('confirmation_runner', 'PASS', 'Prepared msr_lab.study executor; GPU study NOT RUN; full provenance replay and exclusive receipt required; legacy runner forbidden')
    return {'confirmation_open': False, 'test_consumed_by_this_command': False, 'checks': rows,
            'config_sha256': sha256(root/'configs/research_v3.json'), 'scope': 'metadata/software readiness only, no audio read'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    result = audit()
    with run_directory(args.out, ' '.join(sys.argv), kind='read_only_readiness', packages=['torch']) as record:
        write_json(Path(args.out)/'readiness.json', result)
        record['confirmation_open'] = False
        record['test_consumed'] = False
    print(json.dumps(result, indent=2))
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
