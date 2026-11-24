"""Package the separate CPU diagnostic requested by C2-075."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from src.lanes.c3.eval.manifest_v33 import validate_request
from package_v33 import package


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('request'); parser.add_argument('--name', required=True)
    parser.add_argument('--account', default='vanthinhh'); args = parser.parse_args()
    path = Path(args.request)
    assert str(path).startswith('outputs/lanes/c3/') and '..' not in path.parts
    spec = json.loads(path.read_text())
    rows = Path('outputs/lanes/c3/splits_v33/DEV_FIT_rows.jsonl')
    lock = Path('outputs/lanes/c3/splits_v33/lock.json')
    assert spec['split_lock_sha256'] == hashlib.sha256(lock.read_bytes()).hexdigest()
    membership = {row['row_id']: row for row in map(json.loads, rows.read_text().splitlines())}
    validate_request(spec, membership)
    spec['membership'] = [membership[item['row_id']] for item in spec['items']]
    spec['request_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
    names = ['src/lanes/c3/waveform_diagnostics_v33.py', 'src/lanes/c3/eval/devfit_score_worker.py',
             'src/lanes/c3/eval/manifest_v33.py', 'src/lanes/c3/latent/transport.py']
    files = {name: Path(name).read_text() for name in names}
    metric_only = {'vanthinhh/sc203-c3-v33-metric-assets-r1',
                   'lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'}
    kernels = [ref for ref in spec.pop('kernel_sources') if ref not in metric_only]
    spec.pop('dataset_sources', None)
    package(args.name, args.account, files, spec,
            [str(path), str(rows), str(lock), 'scripts/lanes/c3/package_v33.py',
             'scripts/lanes/c3/prepare_waveform_diagnostics_v33.py', 'docs/lanes/c3/learn/D7_waveform_diagnostics.md'],
            entrypoint='src.lanes.c3.waveform_diagnostics_v33', task='D.7',
            result_root='c3-v33-waveform-diagnostics', kernels=kernels, gpu=False)


if __name__ == '__main__':
    main()
