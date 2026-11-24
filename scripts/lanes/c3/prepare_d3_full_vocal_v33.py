"""Prepare the exact C1-080 D3 source; final C1 approval stays a separate pin."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from src.lanes.c3.d3_contract_v33 import BUDGET, KERNEL_REF, LIMITS, REQUEST_SHA256, validate_spec
from src.lanes.c3.eval.manifest_v33 import validate_request
from package_v33 import package
from guard_c3 import committed, guard

ALLOCATION_COMMIT = 'af197c8f7d60cfc87039a453bda749e4c3721583'
ALLOCATION_PATH = 'outputs/v33/provenance/d3_scoring_allocation_v33.json'
REQUEST = 'outputs/lanes/c3/requests/d3_paired_full_vocal_plan_v33.json'
AUDIT_JOB = 'c3-v33-d3-full-mount-audit-r1'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    guard()
    raw = committed(ROOT / REQUEST)
    assert digest(raw) == REQUEST_SHA256
    request = json.loads(raw)
    rows = Path('outputs/lanes/c3/splits_v33/DEV_FIT_rows.jsonl')
    lock = Path('outputs/lanes/c3/splits_v33/lock.json')
    membership = {r['row_id']: r for r in map(json.loads, committed(rows).decode().splitlines())}
    validate_request(request, membership)
    assert request['split_lock_sha256'] == digest(committed(lock))
    allocation_raw = subprocess.check_output(['git', 'show', ALLOCATION_COMMIT + ':' + ALLOCATION_PATH])
    allocation = json.loads(allocation_raw)
    assert allocation['status'] == 'ALLOCATED_PENDING_FINAL_REVIEW'
    assert allocation['submission_authorized'] is False and allocation['allocated_gpu_hours'] == 2
    assert allocation['plan_request_sha256'] == REQUEST_SHA256 and allocation['kernel_ref'] == KERNEL_REF
    allocation_pin = dict(source_commit=ALLOCATION_COMMIT, source_path=ALLOCATION_PATH,
                          sha256=digest(allocation_raw), message_id='C1-080')
    proof_path = Path('outputs/lanes/c3/provenance') / (AUDIT_JOB + '_verified.json')
    proof_raw = committed(proof_path)
    proof = json.loads(proof_raw)
    assert proof['status'] == 'VERIFIED_BOUND_COMBINED_MOUNT_AUDIT' and proof['assets'] == 97
    assert proof['request_sha256'] == REQUEST_SHA256
    audit_manifest_path = Path('outputs/lanes/c3/jobs') / AUDIT_JOB / 'manifest.json'
    audit_manifest = json.loads(committed(audit_manifest_path))
    audit_result_path = audit_manifest_path.parent / 'collected' / audit_manifest['result_path']
    assert digest(committed(audit_result_path)) == proof['result_sha256']
    audit_pin = dict(proof_path=str(proof_path), proof_sha256=digest(proof_raw),
                     result_sha256=proof['result_sha256'], kernel_ref=proof['kernel_ref'])
    history_path = Path('outputs/lanes/c3/provenance/d3_historical_refs_v33.json')
    history_raw = committed(history_path)
    history = json.loads(history_raw)
    assert history['all_reconciled'] is True
    assert {r['kernel_ref'] for r in history['refs']} == {
        'vanthinhh/sc203-c3-v33-d3-p001-full-r2',
        'vanthinhh/sc203-c3-v33-d3-p002-full-r2'}
    assert all(r['state'] in {None, 'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED'}
               and (r['state'] is not None or r['proof']['status'] == 'ABSENT_IN_AUTHENTICATED_SC203_PROFILE')
               for r in history['refs'])
    main_names = ['scorer_v33.py', 'manifest_v33.py', 'devfit_score_worker.py', 'c1_runtime.py',
                  'c1_sources.json', 'c1_metric_pins.json', 'sonicmaster_types.py', 'msr.py', 'lsd.py',
                  'vendor/msrkit/calculate_metrics.py']
    main_paths = ['src/lanes/c3/eval/' + name for name in main_names]
    main_paths += ['src/lanes/c3/latent/transport.py',
                   'src/lanes/c3/vendor/sonicmaster/evaluation/evaluate_control_multiple_degs_mass.py']
    for path in main_paths:
        assert subprocess.check_output(['git', 'show', request['requested_harness_commit'] + ':' + path]) == committed(path)
    vocal_paths = ['src/lanes/c3/eval/' + name for name in ['vocal_worker_v33.py', 'extractors.py',
                   'separator_pins.json', 'separator_sources.json', 'c1_runtime.py', 'msr.py',
                   'devfit_score_worker.py', 'manifest_v33.py', 'vendor/msrkit/calculate_metrics.py']]
    vocal_paths += ['src/lanes/c3/latent/transport.py']
    vocal_path = Path('outputs/lanes/c3/provenance/vocal_extractor_v33.json')
    vocal_raw = committed(vocal_path)
    vocal_pin = json.loads(vocal_raw)
    for name, value in vocal_pin['source_files_sha256'].items():
        assert digest(committed(Path('src/lanes/c3/eval') / name)) == value
    separator = json.loads(committed('src/lanes/c3/eval/separator_pins.json'))
    kernels = sorted(set(request['kernel_sources'] + separator['kernel_sources'] +
                         ['lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110']) -
                     {'vanthinhh/sc203-c3-v33-metric-assets-r1'})
    datasets = sorted(set(request.get('dataset_sources', []) + separator['dataset_sources'] +
                          ['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110']))
    assert kernels == proof['kernel_sources'] and datasets == proof['dataset_sources']
    common = copy.deepcopy(request)
    for field in ['kernel_sources', 'dataset_sources', 'gpu_budget']:
        common.pop(field, None)
    common.update(membership=[membership[item['row_id']] for item in request['items']],
                  request_sha256=REQUEST_SHA256)
    full = dict(common, source_hashes={path: digest(committed(path)) for path in main_paths})
    vocal = dict(common, source_hashes={path: digest(committed(path)) for path in vocal_paths},
                 vocal_pin=vocal_pin, vocal_pin_sha256=digest(vocal_raw))
    spec = dict(common, components=dict(main=full, vocal=vocal), gpu_budget=dict(BUDGET),
                component_timeout_seconds=dict(LIMITS), worker_deadline_seconds=3300,
                allocation_pin=allocation_pin, audit_pin=audit_pin,
                historical_ref_pin=dict(path=str(history_path), sha256=digest(history_raw)))
    validate_spec(spec)
    paths = sorted(set(main_paths + vocal_paths + ['src/lanes/c3/full_vocal_session_v33.py',
                   'src/lanes/c3/d3_contract_v33.py', 'src/lanes/c3/d3_full_vocal_session_v33.py']))
    inputs = [REQUEST, str(rows), str(lock), str(vocal_path), str(proof_path), str(audit_manifest_path),
              str(audit_result_path), str(history_path), 'scripts/lanes/c3/prepare_d3_full_vocal_v33.py',
              'scripts/lanes/c3/d3_gpu_budget.py', 'scripts/lanes/c3/job_c3.py',
              'scripts/lanes/c3/package_v33.py', 'docs/lanes/c3/D3_FULL_VOCAL_PLAN_v33.md']
    folder = package('c3-v33-d3-full-vocal-r1', 'vanthinhh',
                     {path: committed(path).decode() for path in paths}, spec, inputs,
                     entrypoint='src.lanes.c3.d3_full_vocal_session_v33', result_root='c3-v33-full-vocal',
                     task='D.7', kernels=kernels, datasets=datasets, gpu=True)
    path = folder / 'manifest.json'
    manifest = json.loads(path.read_text())
    manifest.update(timeout_s=3600, gpu_budget=dict(BUDGET), submission_requires_budget_authorization=True,
                    final_authorization_status='PENDING_SEPARATE_C1_EXACT_SOURCE_PIN')
    manifest['collect_paths'] += ['c3-v33-full-vocal/progress.json', 'c3-v33-full-vocal/physical-gpus.json']
    for name, root in [('main', 'c3-v33-devfit-scores'), ('vocal', 'c3-v33-vocal')]:
        prefix = 'c3-v33-full-vocal/' + name + '/'
        manifest['collect_paths'] += [prefix + root + '/result.json', prefix + root + '/rows.jsonl',
                                     prefix + 'worker.log', prefix + 'runtime-lock.json',
                                     prefix + 'offline-bootstrap/result.json']
    path.write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps(dict(script_sha256=manifest['script_sha256'], timeout_s=3600,
                          final_submission_authorized=False, expected_rows_per_component=42)))


if __name__ == '__main__':
    argparse.ArgumentParser(description=__doc__).parse_args()
    main()
