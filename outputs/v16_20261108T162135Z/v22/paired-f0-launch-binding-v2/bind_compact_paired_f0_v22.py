"""Bind both original-cache F0 arms only after complete-cache and quota proof."""
import argparse
import ast
import base64
import copy
import datetime as dt
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'src']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack
from matched_f0_budget_v22 import derive


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), str(path)
    return dict(path=str(path), sha256=sha(path))


def collection(folder):
    receipt_name = 'summary-collection.json' if (folder / 'summary-collection.json').exists() else 'metadata-collection.json'
    value = read(pin(folder / receipt_name)['path'])
    assert value['status'] == 'COMPLETE'
    assert all(sha(p['path']) == p['sha256'] for p in value['files'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('quota_receipt', type=Path)
    args = parser.parse_args()
    reenter()
    root = BASE.parent
    dest = root / 'v22/paired-f0-launch-binding-v2'
    assert not dest.exists() or not any(dest.iterdir()), 'Preserve any partial binding evidence'
    if dest.exists():
        progress('LOCAL TOOL REPAIR v22/F0 binding: system python lacked torch before any files, job or reservation were created; preserve the empty output directory and continue with the pinned device interpreter. Fix-1 applies; no remote retry or scientific change.')
    audit_owner = BASE / 'full-cache-r1-v22'
    collection(audit_owner)
    full_spec = read(pin(audit_owner / 'spec.json')['path'])
    full_inputs = read(pin(audit_owner / 'inputs.json')['path'])
    assert read(audit_owner / 'latest-status.json')['status'] == 'COMPLETE'
    proof = {name: pin(audit_owner / 'collected-summary/full-train-cache-owner' / filename)
        for name, filename in [('result', 'result.json'), ('cache', 'cache.json'), ('bootstrap', 'bootstrap.json')]}
    result, cache, boot = (read(proof[key]['path']) for key in ('result', 'cache', 'bootstrap'))
    assert result['cache']['sha256'] == proof['cache']['sha256']
    assert result['source_hashes'] == boot['source_hashes'] == full_inputs['source_hashes']
    assert cache['status'] == 'VERIFIED_TRAIN_AUDIO_AND_EC'
    profile_owner = BASE / 'f0-profile-v22'
    collection(profile_owner)
    device_pin = pin(profile_owner / 'collected/f0-profile/result.json')
    accounting_pin = pin(profile_owner / 'gpu-accounting.json')
    quota_pin = pin(args.quota_receipt)
    quota = copy.deepcopy(read(args.quota_receipt))
    quota['age_seconds'] = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(quota['utc'])).total_seconds()
    assert quota['account'] == full_inputs['account'] == 'lquangnhtt'
    # No hidden prior scientific arm or additional GPU profile can be omitted.
    gpu_f0 = []
    for p in BASE.glob('*/spec.json'):
        if 'f0' in p.parent.name and read(p).get('gpu') and (p.parent / 'submission-intent.json').exists():
            gpu_f0.append(p.parent.name)
    assert gpu_f0 == ['f0-profile-v22'], 'Reconcile every prior F0 GPU attempt before binding'
    templates = {arm: read(pin(root / 'v22/paired-f0-preparation-v1' / (arm.lower() + '-template.json'))['path'])
        for arm in ('FGD', 'DFT')}
    assert templates['FGD']['training'] == templates['DFT']['training']
    derived = derive(templates['FGD'], read(device_pin['path']), result, read(accounting_pin['path']),
        {'lquangnhtt': quota}, {'FGD': 'lquangnhtt', 'DFT': 'lquangnhtt'})
    sigma_pin = pin(root / 'v22/f0-sigma-original40-v1/sigma.json')
    metric_pin = pin(BASE / 'baseline-score-dev-pilot/collected/fgd-baseline-scored/run-lock.json')
    metric_binding = read(metric_pin['path'])['metric_binding']
    common = full_inputs['cache']
    assert templates['FGD']['train_manifest'] == common['manifest']
    assert read(sigma_pin['path'])['source_analysis_sha256'] == common['phase_r_analysis']['sha256']
    progress('PRE-STEP v22/immutable paired F0 binding: authority=v22 sections 2/V.4 and 5b/5e; duplicate check=both scientific arms unsubmitted and original profile is the only prior F0 GPU intent, complete 21-owner cache collected and pinned; account=lquangnhtt; quota=committed fresh explicit-account receipt covering both reservations. Bind same steps, data, sigma, capacity, losses and allocated timeout; no job or scientific metric in this step.')
    dest.mkdir(parents=True, exist_ok=True)
    plans = derived['plans']
    for arm, plan in plans.items():
        template = templates[arm]
        plan.update(train_manifest_sha256=template['train_manifest']['sha256'],
            dev_manifest_sha256=template['dev_manifest']['sha256'], select_manifest_sha256=template['select_manifest']['sha256'],
            sigma_receipt_sha256=sigma_pin['sha256'], vae_weights_sha256=full_inputs['model_files']['vae_weights']['sha256'],
            metric_binding=metric_binding, phase_r_analysis_sha256=common['phase_r_analysis']['sha256'])
    from sonic_panel.paired_decoder_training import validate_matched_plans
    budgets = validate_matched_plans(plans)
    plans_path = dest / 'matched-plans.json'
    plans_path.write_text(json.dumps(plans, indent=2) + '\n')
    # Recover exactly the already-certified full-cache files from its immutable bundle.
    source_path = Path(full_spec['script'])
    assert sha(source_path) == full_spec['script_sha256']
    tree = ast.parse(source_path.read_text())
    encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
    bundle = json.loads(zlib.decompress(base64.b64decode(encoded)))
    assert bundle['spec'] == full_inputs
    files = {}
    for name, text in bundle['files'].items():
        path = dest / 'package' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        files[name] = str(path)
    omitted = {row['pin']['path']: row['pin']['sha256'] for row in full_inputs['metadata_transport']}
    assert len(omitted) == 42 and not set(omitted).intersection(files)
    assert all(omitted.get(name) == digest if name in omitted else sha(files[name]) == digest
        for name, digest in full_inputs['source_hashes'].items())
    entry_prep = read(pin(root / 'v22/paired-f0-entry-preparation-v1/receipt.json')['path'])
    for name, digest in entry_prep['source_hashes'].items():
        path = root / 'v22/paired-f0-entry-preparation-v1/package' / name
        assert sha(path) == digest
        files[name] = str(path)
    compact_root = root / 'v22/paired-f0-owner-transport-preparation-v1'
    compact = read(pin(compact_root / 'receipt.json')['path'])
    assert compact['status'] == 'PREPARED_COMPACT_ORIGINAL_F0_METADATA_TRANSPORT' and compact['tests'] == 22
    for name, digest in compact['source_hashes'].items():
        path = compact_root / 'package' / name
        assert pin(path)['sha256'] == digest
        files[name] = str(path)
    cache_inputs_pin = pin(audit_owner / 'inputs.json')
    for p in [plans_path, Path(sigma_pin['path']), Path(cache_inputs_pin['path'])]:
        files[str(p)] = str(p)
    original = dict(proof, owner_ref=full_spec['ref'])
    folders = []
    for arm, plan in plans.items():
        feasibility_path = dest / (arm.lower() + '-feasibility.json')
        feasibility_path.write_text(json.dumps(dict(plan['feasibility'], evidence=dict(device=device_pin,
            complete_cache=proof['result'], original_profile_accounting=accounting_pin, quota=quota_pin)), indent=2) + '\n')
        # The numerical plan must equal the worker's pinned feasibility exactly.
        plan['feasibility'] = read(feasibility_path)
        files[str(feasibility_path)] = str(feasibility_path)
        oracle = copy.deepcopy(templates[arm])
        oracle.update(status='BOUND_ORIGINAL_CACHE_PENDING_FIRST_SUBMISSION', phase_r_audit=common['phase_r_audit'],
            phase_r_analysis=common['phase_r_analysis'], sigma_receipt=sigma_pin, train_cache=proof['cache'],
            runtime_bootstrap=proof['bootstrap'], execution_feasibility=dict(path=str(feasibility_path), sha256=sha(feasibility_path)),
            source_hashes=full_inputs['source_hashes'], metric_binding=metric_binding,
            training=plan['training'], execution=plan['execution'])
        for key in ('vae_config', 'vae_weights'):
            p = full_inputs['model_files'][key]
            oracle[key] = dict(path=p['name'], sha256=p['sha256'])
        folders.append((arm, oracle))
    plans_path.write_text(json.dumps(plans, indent=2) + '\n')
    plan_pin = dict(path=str(plans_path), sha256=sha(plans_path))
    budgets = validate_matched_plans(plans)
    subprocess.run(['python3', '-m', 'py_compile', *[path for name, path in files.items() if name.endswith('.py')]], check=True)
    submitted_folders = []
    for arm, oracle in folders:
        oracle['matched_plans'] = plan_pin
        spec = dict(account='lquangnhtt', oracle=oracle, original_full_cache=original,
            offline_bootstrap=full_inputs['offline_bootstrap'], model_files=full_inputs['model_files'],
            gate_archive=full_inputs['gate_archive'], gate_members=full_inputs['gate_members'],
            entry_source_hashes=entry_prep['source_hashes'], original_cache_inputs=cache_inputs_pin,
            compact_transport_source_hashes=compact['source_hashes'])
        entry = ('import time\nsession_started=time.monotonic()\n'
            'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
            'sys.path[:0]=["tests/v21","tests/v22"]\n'
            'from paired_f0_owner_transport_v22 import main\nmain(bundle["spec"],session_started)')
        folder = pack(arm.lower() + '-f0-oracle-v22', 'lquangnhtt', files, entry, spec,
            gpu=True, timeout=plan['execution']['remote_timeout_seconds'],
            datasets=full_spec['datasets'], kernels=full_spec['kernels'] + [full_spec['ref']])
        assert Path(read(folder / 'spec.json')['script']).stat().st_size < 1_000_000
        submitted_folders.append(str(folder))
    record = dict(utc=utc(), status='BOUND_MATCHED_F0_PENDING_PRIVATE_PREFLIGHT', folders=submitted_folders,
        original_cache=proof, device_profile=device_pin, accounting=accounting_pin, quota=quota_pin,
        matched_plans=plan_pin, budgets=budgets, derivation=derived['derivation'],
        original_worker_unchanged=True, compact_transport=pin(compact_root / 'receipt.json'), training_jobs=0, metric_calls=0, gpu_hours=0,
        next='Read original full-cache private input as recipient, then first-submit each immutable arm with fresh live quota and ledger reservation. No scientific gate has passed.')
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v22/paired immutable F0 bundles prepared, fixed_steps=' + str(derived['derivation']['fixed_steps']) + '; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 bind matched original-cache FGD and DFT oracle pilots', record['next'], [dest, *submitted_folders])
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), folders=submitted_folders)), flush=True)


if __name__ == '__main__':
    main()
