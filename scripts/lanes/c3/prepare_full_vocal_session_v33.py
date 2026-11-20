"""Package paired E2/E3 full scoring or its CPU mount audit without math edits."""
import argparse
import base64
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zlib
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from src.lanes.c3.eval.manifest_v33 import validate_request
from package_v33 import package


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('request'); parser.add_argument('--name', required=True)
    parser.add_argument('--account', default='vanthinhh')
    parser.add_argument('--budget'); parser.add_argument('--audit-only', action='store_true')
    parser.add_argument('--plan-document', default='docs/lanes/c3/E2_FULL_BUDGET_PLAN_v33.md')
    args = parser.parse_args()
    request = Path(args.request)
    assert str(request).startswith('outputs/lanes/c3/') and '..' not in request.parts
    plan_document = Path(args.plan_document)
    assert str(plan_document).startswith('docs/lanes/c3/') and '..' not in plan_document.parts
    raw = json.loads(request.read_text())
    assert raw['profile'] == 'full'
    rows = Path('outputs/lanes/c3/splits_v33/DEV_FIT_rows.jsonl')
    lock = Path('outputs/lanes/c3/splits_v33/lock.json')
    membership = {row['row_id']: row for row in map(json.loads, rows.read_text().splitlines())}
    assert raw['split_lock_sha256'] == digest(lock)
    validate_request(raw, membership)
    main_names = ['scorer_v33.py', 'manifest_v33.py', 'devfit_score_worker.py', 'c1_runtime.py',
                  'c1_sources.json', 'c1_metric_pins.json', 'sonicmaster_types.py', 'msr.py', 'lsd.py',
                  'vendor/msrkit/calculate_metrics.py']
    main_paths = ['src/lanes/c3/eval/' + name for name in main_names]
    main_paths += ['src/lanes/c3/latent/transport.py',
                   'src/lanes/c3/vendor/sonicmaster/evaluation/evaluate_control_multiple_degs_mass.py']
    for path in main_paths:
        assert subprocess.check_output(['git', 'show', raw['requested_harness_commit'] + ':' + path]) == Path(path).read_bytes()
    vocal_paths = ['src/lanes/c3/eval/' + name for name in ['vocal_worker_v33.py', 'extractors.py',
                   'separator_pins.json', 'separator_sources.json', 'c1_runtime.py', 'msr.py',
                   'devfit_score_worker.py', 'manifest_v33.py', 'vendor/msrkit/calculate_metrics.py']]
    vocal_paths += ['src/lanes/c3/latent/transport.py']
    vocal_path = Path('outputs/lanes/c3/provenance/vocal_extractor_v33.json')
    vocal_pin = json.loads(vocal_path.read_text())
    for name, value in vocal_pin['source_files_sha256'].items():
        assert digest(Path('src/lanes/c3/eval', name)) == value
    separator_path = Path('src/lanes/c3/eval/separator_pins.json')
    separator = json.loads(separator_path.read_text())
    kernels = sorted(set(raw['kernel_sources'] + separator['kernel_sources'] +
                         ['lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110']) -
                     {'vanthinhh/sc203-c3-v33-metric-assets-r1'})
    datasets = sorted(set(raw.get('dataset_sources', []) + separator['dataset_sources'] +
                          ['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110']))
    common = copy.deepcopy(raw)
    common.pop('kernel_sources', None); common.pop('dataset_sources', None); common.pop('gpu_budget', None)
    common.update(membership=[membership[item['row_id']] for item in raw['items']],
                  request_sha256=digest(request))
    full = dict(common, source_hashes={path: digest(path) for path in main_paths})
    vocal = dict(common, source_hashes={path: digest(path) for path in vocal_paths},
                 vocal_pin=vocal_pin, vocal_pin_sha256=digest(vocal_path))
    inputs = [str(request), str(rows), str(lock), str(vocal_path),
              'scripts/lanes/c3/prepare_full_vocal_session_v33.py', 'scripts/lanes/c3/package_v33.py',
              str(plan_document)]
    if args.audit_only:
        metric_path = Path('src/lanes/c3/eval/c1_metric_pins.json')
        bundle_path = Path('src/lanes/c3/eval/c1_sources.json')
        metric = json.loads(metric_path.read_text()); bundle = json.loads(bundle_path.read_text())
        unpacked = json.loads(zlib.decompress(base64.b64decode(bundle['payload'])))
        metric_assets = json.loads(unpacked['metric-cache-manifest.json'])['files']
        assets = [dict(path=pin['name'], sha256=pin['sha256'], unique_path=True) for pin in metric_assets]
        assets += [dict(path='offline-wheels.bin', sha256=metric['offline_bootstrap']['archive_sha256'], unique_path=True),
                   dict(path='visqol-build/visqol', sha256=metric['visqol']['binary_sha256']),
                   dict(path='visqol-build/libsvm_nu_svr_model.txt', sha256=metric['visqol']['model_sha256']),
                   dict(path='k0-stage/result.json', sha256=separator['runtime_sha256']),
                   dict(path='v29-train-stage/result.json', sha256=separator['stage_sha256']),
                   dict(path='analysis-wheels.bin', sha256=separator['analysis_wheels']['archive_sha256'])]
        assets += [dict(path=pin['path'], sha256=pin['sha256']) for pin in separator['assets']]
        assets += [dict(path=pin['file'], sha256=pin['sha256']) for pin in separator['demucs_checkpoints']]
        for item in raw['items']:
            assets.append({key: item['reference_record'][key] for key in ['path', 'sha256']})
            assets += [{key: pin[key] for key in ['path', 'sha256']} for pin in item['arms'].values()]
        assets = list({(pin['path'], pin['sha256']): pin for pin in assets}.values())
        path = 'src/lanes/c3/full_runtime_audit_v33.py'
        spec = dict(assets=assets, request_sha256=digest(request),
                    mount_kernel_sources=kernels, mount_dataset_sources=datasets)
        inputs += [str(separator_path), str(metric_path), str(bundle_path)]
        package(args.name, args.account, {path: Path(path).read_text()}, spec, inputs,
                entrypoint='src.lanes.c3.full_runtime_audit_v33', result_root='c3-v33-full-runtime-audit',
                task='D.7', kernels=kernels, datasets=datasets, gpu=False)
        return
    if args.budget:
        path = Path(args.budget)
        assert str(path).startswith('outputs/lanes/c3/') and '..' not in path.parts
        budget = json.loads(path.read_text()); inputs.append(str(path))
        from iad_gpu_budget import validate_budget
        validate_budget(budget)
    else:
        budget = dict(campaign='C2-v33-E2-E3-render-eval', stage='E2', submission_authorized=False,
                      authorized_by='C2', authorization_message_id='PENDING', reservation_id='DRAFT-e2-combined',
                      allocated_gpu_count=2, server_timeout_seconds=7200, reserved_gpu_hours=4,
                      failure_refund_allowed=False, minimum_session_seconds=7200)
    assert budget['server_timeout_seconds'] == 7200 and budget['reserved_gpu_hours'] == 4
    assert budget.get('minimum_session_seconds') == 7200
    inputs.append('scripts/lanes/c3/iad_gpu_budget.py')
    paths = sorted(set(main_paths + vocal_paths + ['src/lanes/c3/full_vocal_session_v33.py']))
    spec = dict(common, components=dict(main=full, vocal=vocal), gpu_budget=budget,
                component_timeout_seconds=dict(main=6000, vocal=900), worker_deadline_seconds=6900)
    folder = package(args.name, args.account, {path: Path(path).read_text() for path in paths}, spec, inputs,
                     entrypoint='src.lanes.c3.full_vocal_session_v33', result_root='c3-v33-full-vocal',
                     task='D.7', kernels=kernels, datasets=datasets, gpu=True)
    manifest_path = folder / 'manifest.json'; manifest = json.loads(manifest_path.read_text())
    manifest.update(timeout_s=7200, gpu_budget=budget, submission_requires_budget_authorization=True)
    manifest['collect_paths'] += ['c3-v33-full-vocal/progress.json', 'c3-v33-full-vocal/physical-gpus.json']
    for name, root in [('main', 'c3-v33-devfit-scores'), ('vocal', 'c3-v33-vocal')]:
        prefix = 'c3-v33-full-vocal/' + name + '/'
        manifest['collect_paths'] += [prefix + root + '/result.json', prefix + root + '/rows.jsonl',
                                     prefix + 'worker.log', prefix + 'runtime-lock.json',
                                     prefix + 'offline-bootstrap/result.json']
    manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps(dict(script_sha256=manifest['script_sha256'], timeout_s=7200,
                          submission_authorized=budget['submission_authorized'], paired_rows=168)))


if __name__ == '__main__':
    main()
