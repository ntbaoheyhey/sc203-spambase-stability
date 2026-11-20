"""Package a separately pinned vocal supplement for an existing DEV_FIT request."""
import argparse
import copy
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
    parser.add_argument('--account', default='cementtttt')
    parser.add_argument('--controls', action='store_true')
    args = parser.parse_args()
    request = Path(args.request)
    assert str(request).startswith('outputs/lanes/c3/') and '..' not in request.parts
    spec = copy.deepcopy(json.loads(request.read_text()))
    rows = Path('outputs/lanes/c3/splits_v33/DEV_FIT_rows.jsonl')
    lock = Path('outputs/lanes/c3/splits_v33/lock.json')
    membership = {row['row_id']: row for row in map(json.loads, rows.read_text().splitlines())}
    assert spec['split_lock_sha256'] == hashlib.sha256(lock.read_bytes()).hexdigest()
    validate_request(spec, membership)
    spec['membership'] = [membership[item['row_id']] for item in spec['items']]
    spec['request_sha256'] = hashlib.sha256(request.read_bytes()).hexdigest()
    vocal_path = Path('outputs/lanes/c3/provenance/vocal_extractor_v33.json')
    spec['vocal_pin'] = json.loads(vocal_path.read_text())
    spec['vocal_pin_sha256'] = hashlib.sha256(vocal_path.read_bytes()).hexdigest()
    if args.controls:
        spec['controls_row_id'] = next(item['row_id'] for item in spec['items'] if item['vocal_label'] == 'vocal')
    paths = ['src/lanes/c3/eval/' + name for name in ['vocal_worker_v33.py', 'extractors.py',
             'separator_pins.json', 'separator_sources.json', 'c1_runtime.py', 'msr.py',
             'devfit_score_worker.py', 'manifest_v33.py', 'vendor/msrkit/calculate_metrics.py']]
    paths += ['src/lanes/c3/latent/transport.py']
    files = {path: Path(path).read_text() for path in paths}
    pin = json.loads(Path('src/lanes/c3/eval/separator_pins.json').read_text())
    for name, digest in spec['vocal_pin']['source_files_sha256'].items():
        assert hashlib.sha256(Path('src/lanes/c3/eval', name).read_bytes()).hexdigest() == digest
    metric_only = {'vanthinhh/sc203-c3-v33-metric-assets-r1',
                   'lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'}
    kernels = sorted(set(spec.pop('kernel_sources') + pin['kernel_sources']) - metric_only)
    spec.pop('dataset_sources', None)
    package(args.name, args.account, files, spec,
            [str(request), str(rows), str(lock), str(vocal_path), 'scripts/lanes/c3/prepare_vocal_v33.py',
             'scripts/lanes/c3/package_v33.py', 'docs/lanes/c3/VOCAL_METRIC_v33.md'],
            entrypoint='src.lanes.c3.eval.vocal_worker_v33', task='D.3', result_root='c3-v33-vocal',
            kernels=kernels, datasets=pin['dataset_sources'], gpu=True)


if __name__ == '__main__':
    main()
