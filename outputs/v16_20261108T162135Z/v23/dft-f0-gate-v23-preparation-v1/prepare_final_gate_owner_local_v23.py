"""Bind one full-support arm only after all nineteen original score collections."""
import ast
import base64
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))


def main():
    arm = sys.argv[1].upper()
    assert arm in ('FGD', 'DFT')
    docs = reenter()
    name = arm.lower() + '-f0-gate-v23'
    assert not (BASE / name).exists()
    assert not any(name in row['ref'] for row in read(BASE / 'kaggle-runs.json')['runs'])
    certificate_pin = pin(BASE / 'f0-score-audit-check-v23/collected-summary/f0-score-audit-contracts/result.json')
    certificate = read(certificate_pin['path'])
    assert certificate['status'] == 'PASS_F0_SCORE_RECEIPT_AUDIT_CONTRACTS'
    assert certificate['tests'] == 7 and certificate['errors'] == certificate['failures'] == 0
    first = BASE / {'FGD': 'fgd-f0-score-01-temp-v23', 'DFT': 'dft-f0-score-01-r1-v23'}[arm]
    meta = read(pin(first / 'spec.json')['path'])
    assert pin(meta['script'])['sha256'] == meta['script_sha256']
    tree = ast.parse(Path(meta['script']).read_text())
    encoded, = [node.args[0].value for node in ast.walk(tree) if isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute) and node.func.attr == 'b64decode']
    payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
    gate = copy.deepcopy(payload['spec'])
    assert gate == read(pin(first / 'inputs.json')['path'])
    manifest = read(pin(gate['manifest']['path'])['path'])
    assert manifest['sources'] == 64 and len(manifest['rows']) == 448
    gate['rows'] = manifest['rows']
    score_inputs, kernels, sources, samples = [], [], set(), set()
    summaries = []
    for index in range(1, 20):
        folder = first if index == 1 else BASE / (arm.lower() + '-f0-score-' + format(index, '02d') + '-v23')
        scorer = read(pin(folder / 'inputs.json')['path'])
        assert scorer['arm'] == arm and scorer['partition_index'] == index
        identity = read(pin(folder / 'submission.json')['path'])
        assert identity['version'] == 1 and identity['kernel_id']
        collection = read(pin(folder / 'summary-collection.json')['path'])
        assert collection['status'] == 'COMPLETE'
        for member in collection['files']:
            assert pin(member['path'])['sha256'] == member['sha256']
        root = folder / 'collected-summary' / (arm.lower() + '-f0-scored')
        bindings = {key: pin(root / filename) for key, filename in
                    [('result', 'result.json'), ('run_lock', 'run-lock.json'), ('metric_audit', 'metric-audit.json')]}
        result = read(bindings['result']['path'])
        assert result['samples'] == len(scorer['rows'])
        assert result['checkpoint_sha256'] == gate['checkpoint']['sha256']
        assert result['metric_audit_sha256'] == bindings['metric_audit']['sha256']
        assert result['official_split'] == 'train' and result['role'] == 'fgd-dev'
        assert result['selection'] is result['fresh_test_accessed'] is False
        owned = {row['source_id'] for row in scorer['rows']}
        ids = {row['id'] for row in scorer['rows']}
        assert not owned.intersection(sources) and not ids.intersection(samples)
        sources.update(owned)
        samples.update(ids)
        for key in ('manifest', 'sigma_receipt', 'training_result', 'training_config',
                    'checkpoint', 'checkpoint_receipt', 'evaluation_spec', 'matched_plans',
                    'phase_r_audit', 'phase_r_analysis', 'metadata_certification', 'source_hashes', 'baseline_owners'):
            assert scorer[key] == gate[key], key
        ref = identity['ref'].removeprefix('/code/')
        score_inputs.append(dict(ref=ref, scorer=scorer, expected_pins=bindings))
        kernels.append(ref)
        summaries.append(bindings['result'])
    assert samples == {row['id'] for row in manifest['rows']} and len(sources) == 64
    dest = BASE.parent / 'v23' / (name + '-preparation-v1')
    assert not dest.exists()
    progress('PRE-STEP v23/full-support ' + arm + ' gate binding: authority=section 2/W.6; duplicate check=all nineteen original score collections and no gate owner; account=' + meta['account'] + '/CPU/GPU=0. Prepare original seal audit and unchanged source-bootstrap on Kaggle only. No local statistical or metric execution.')
    dest.mkdir(parents=True)
    package = dest / 'package'
    files = {}
    for filename, body in payload['files'].items():
        path = package / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body)
        files[filename] = str(path)
    core = Path(certificate_pin['path']).parents[4].parent / 'v23/f0-score-audit-preparation-v1/f0_score_receipt_audit_v23.py'
    core = BASE.parent / 'v23/f0-score-audit-preparation-v1/f0_score_receipt_audit_v23.py'
    assert pin(core)['sha256'] == certificate['source_hashes']['f0_score_receipt_audit_v23.py']
    files['f0_score_receipt_audit_v23.py'] = str(core)
    worker = dest / 'f0_final_gate_worker_v23.py'
    shutil.copyfile('.qa/v21/scripts/f0_final_gate_worker_v23.py', worker)
    files[worker.name] = str(worker)
    files[certificate_pin['path']] = certificate_pin['path']
    for key in ('render_owners', 'prior_f0_score_owners', 'prior_dft_score_owners'):
        gate.pop(key, None)
    # Account-only routing after documented outward IAM rejection.
    route = pin('outputs/v16_20261108T162135Z/v23/f0-gate-owner-local-plan-v2/access-plan.json')
    assert read(route['path'])['jobs'][0]['account'] == 'sirvesta128'
    original_account = meta['account']
    meta['account'] = gate['account'] = 'sirvesta128'
    gate['offline_bootstrap']['account'] = 'sirvesta128'
    spec = dict(account=meta['account'], arm=arm, gate=gate, score_inputs=score_inputs,
                audit_certificate=certificate_pin, offline_bootstrap=gate['offline_bootstrap'],
                orchestration_sources={worker.name: sha(worker), 'f0_score_receipt_audit_v23.py': sha(core)},
                pre_analysis_limit_seconds=21600, scientific_gate_changes=0)
    kernels.append(gate['training_owner_ref'])
    assert len(kernels) == len(set(kernels)) == 20
    entry = ('import time\nsession_started=time.monotonic()\n'
             'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
             'from f0_final_gate_worker_v23 import main\nmain(bundle["spec"],session_started)')
    folder = pack(name, meta['account'], files, entry, spec, timeout=43200,
                  datasets=meta['datasets'], kernels=kernels)
    assert Path(read(folder / 'spec.json')['script']).stat().st_size < 1_000_000
    record = dict(utc=utc(), status='PREPARED_COMPLETE_ORIGINAL_F0_GATE', documents=docs,
                  arm=arm, folder=str(folder), sources=64, samples=448, original_scores=summaries,
                  original_analysis_account=original_account, analysis_account=meta["account"], routing=route,
                  audit_certificate=certificate_pin, metric_calls=0, local_statistical_calls=0,
                  gpu_hours=0, gate_changes=0, private_input_readback_required=True)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v23/full-support gate prepared: ' + arm + '; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v23 bind unchanged full-support ' + arm + ' gate',
               'Verify all twenty original private mounts, then submit this unique CPU gate once. Preserve original scores and thresholds. No fresh-test scoring.',
               [worker, dest / 'receipt.json', dest / Path(__file__).name, folder])
    print(json.dumps(record), flush=True)


if __name__ == '__main__':
    main()
