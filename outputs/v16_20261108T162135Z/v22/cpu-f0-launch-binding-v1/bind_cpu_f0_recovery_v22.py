"""Bind matched CPU recovery from original receipts and measured complete-session bounds."""
import ast
import base64
import copy
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

sys.path[:0] = ['scripts/v21', 'scripts/v20', '.qa/v21/scripts']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack
from cpu_f0_budget_v22 import profile_step_bounds, validate_cpu_matched_plans
from paired_cpu_f0_entry_v22 import checked_cpu_overlay


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))


def collected(folder, relative):
    receipt = next(p for p in [folder / n for n in ('metadata-collection.json', 'summary-collection.json')]
                   if p.exists())
    data = read(pin(receipt)['path'])
    assert data['status'] in ('COMPLETE', 'ERROR')
    assert all(sha(p['path']) == p['sha256'] for p in data['files'])
    path = folder / relative
    assert any(p['path'] == str(path) and p['sha256'] == sha(path) for p in data['files'])
    return pin(path)


def bundle(folder):
    meta, inputs = (read(pin(folder / name)['path']) for name in ('spec.json', 'inputs.json'))
    assert pin(meta['script'])['sha256'] == meta['script_sha256']
    tree = ast.parse(Path(meta['script']).read_text())
    encoded, = [node.args[0].value for node in ast.walk(tree) if isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute) and node.func.attr == 'b64decode']
    value = json.loads(zlib.decompress(base64.b64decode(encoded)))
    assert value['spec'] == inputs
    return meta, inputs, value['files']


def main():
    docs = reenter()
    root = BASE.parent
    dest = root / 'v22/cpu-f0-launch-binding-v1'
    names = {arm: arm.lower() + '-f0-cpu-r1-v22' for arm in ('FGD', 'DFT')}
    assert not dest.exists() and all(not (BASE / name).exists() for name in names.values())
    runs = read(BASE / 'kaggle-runs.json')['runs']
    assert not any(name in row['ref'] for name in names.values() for row in runs)
    profile_pin = collected(BASE / 'f0-train-cpu-v22', 'collected/f0-train-cpu-profile/result.json')
    proof_pin = collected(BASE / 'f0-cpu-check-v22', 'collected/cpu-f0-contracts/result.json')
    cache_pin = collected(BASE / 'full-cache-r1-v22', 'collected-summary/full-train-cache-owner/result.json')
    profile, proof, cache = (read(p['path']) for p in (profile_pin, proof_pin, cache_pin))
    assert proof['status'] == 'PASS_PINNED_CPU_F0_EXECUTION_CONTRACTS' and proof['tests'] == 16
    assert cache['status'] == 'PASS_COMPLETE_ORIGINAL_TRAIN_CACHE_CPU_AUDIT'
    assert profile['runtime'] == proof['runtime'] == cache['runtime']
    original_plans_pin = pin(root / 'v22/paired-f0-launch-binding-v2/matched-plans.json')
    original_plans = read(original_plans_pin['path'])
    templates = {}
    original_sources = {}
    accounts = {}
    accounting = {}
    profile_accounting = pin(BASE / 'f0-profile-v22/gpu-accounting.json')
    for arm in names:
        folder = BASE / (arm.lower() + '-f0-oracle-v22')
        assert read(folder / 'latest-status.json')['status'] == 'ERROR'
        meta, inputs, sources = bundle(folder)
        assert meta['account'] == 'lquangnhtt' and meta['gpu']
        assert inputs['oracle']['matched_plans'] == original_plans_pin
        templates[arm], original_sources[arm], accounts[arm] = inputs, sources, meta
        accounting[arm] = pin(folder / 'gpu-accounting.json')
        a = read(accounting[arm]['path'])
        assert a['status'] == 'TERMINAL_WITHIN_RESERVED_BOUND' and not a['pending_reservation']
        assert a['terminal_status'] == 'ERROR' and a['charged_t4_hours'] >= a['logged_t4_hours']
    assert accounts['FGD']['datasets'] == accounts['DFT']['datasets']
    assert accounts['FGD']['kernels'] == accounts['DFT']['kernels']
    assert original_sources['FGD'] == original_sources['DFT']
    measured = profile_step_bounds(profile)
    io_max = max(row['seconds'] for row in cache['load_timings'])
    assert math.isfinite(io_max) and io_max > 0
    io_bound = 2 * io_max
    step_bound = math.ceil(max(measured.values()) + io_bound + 1)
    load_max = max(row['load_seconds'] for row in profile['arms'])
    setup_bound = max(max(p['feasibility']['setup_seconds_bound'] for p in original_plans.values()),
                      math.ceil(2 * (cache['session_wall_seconds'] + load_max) + 60))
    final_bound = max(p['feasibility']['finalization_seconds_bound'] for p in original_plans.values())
    steps = original_plans['FGD']['training']['max_steps']
    assert steps == original_plans['DFT']['training']['max_steps']
    train_bound = steps * step_bound
    projected = setup_bound + train_bound + step_bound + final_bound
    timeout = math.ceil(projected / 60) * 60
    assert timeout <= 43200, 'Complete CPU recovery does not fit a session; park, never truncate steps'
    plans = {}
    for arm, original in original_plans.items():
        plan = copy.deepcopy(original)
        plan.update(original_plan=copy.deepcopy(original), cpu_profile=profile)
        plan['training'].update(max_training_seconds=train_bound,
                                checkpoint_seconds=min(original['training']['checkpoint_seconds'], 1800-step_bound))
        plan['execution'].update(device='cpu', t4_count=0, cpu_threads=2, initialization='fresh_original_seed',
                                 synthetic_checkpoint_reuse=False, partial_checkpoint_reuse=False,
                                 remote_timeout_seconds=timeout)
        prior = read(profile_accounting['path'])['charged_t4_hours'] * 3600
        prior += read(accounting[arm]['path'])['charged_t4_hours'] * 3600
        plan['feasibility'] = dict(status='PASS_CPU_RECOVERY', arm=arm, account='lquangnhtt',
            t4_count=0, session_limit_seconds=timeout, prior_f0_t4_seconds=prior,
            other_f0_reserved_t4_seconds=0, prior_f0_accounting_complete=True,
            setup_seconds_bound=setup_bound, step_seconds_bound=step_bound,
            finalization_seconds_bound=final_bound, step_bound_includes_checkpoint_io=True,
            real_cache_io_step_seconds_bound=io_bound, projected_session_seconds=projected,
            evidence=dict(cpu_profile=profile_pin, cpu_contracts=proof_pin, complete_cache=cache_pin,
                          original_plans=original_plans_pin, original_profile_accounting=profile_accounting,
                          original_arm_accounting=accounting[arm]),
            quota='CPU only; no new GPU reservation; all prior reservations remain fully charged')
        plans[arm] = plan
    budgets = validate_cpu_matched_plans(plans)
    progress('PRE-STEP v22/matched CPU recovery binding: authority=v22 sections 2/V.4/5b/5e; '
             'duplicate check=both original CUDA pilots terminal, collected and accounted; CPU timing '
             'and contracts complete; no recovery identity or folder; account=lquangnhtt/CPU/GPU=0. '
             'Keep original full step count, seed, model, data, loss and source bytes; fresh zero-init. '
             'Complete measured setup/compute/cache/checkpoint envelope fits before any submission.')
    dest.mkdir(parents=True, exist_ok=False)
    package = dest / 'package'
    files = {}
    for name, body in original_sources['FGD'].items():
        target = package / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body)
        files[name] = str(target)
    cpu_root = root / 'v22/cpu-f0-contracts-v1/package'
    for name, digest in proof['cpu_source_hashes'].items():
        source = cpu_root / name
        assert pin(source)['sha256'] == digest
        target = package / name
        shutil.copyfile(source, target)
        files[name] = str(target)
    plans_path = dest / 'matched-plans.json'
    plans_path.write_text(json.dumps(plans, indent=2) + '\n')
    plan_pin = dict(path=str(plans_path), sha256=sha(plans_path))
    files[str(plans_path)] = str(plans_path)
    files[proof_pin['path']] = proof_pin['path']
    for arm in names:
        path = dest / (arm.lower() + '-feasibility.json')
        path.write_text(json.dumps(plans[arm]['feasibility'], indent=2) + '\n')
        files[str(path)] = str(path)
    entry = ('import time\nsession_started=time.monotonic()\n'
        'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
        'sys.path[:0]=["tests/v21","tests/v22"]\n'
        'from sonic_panel.fgd_contracts import pinned_json,sha256_file\n'
        'spec=bundle["spec"]\n'
        'for name,digest in spec["compact_transport_source_hashes"].items():\n'
        ' assert sha256_file(name)==digest\n'
        'proof=pinned_json(spec["cpu_runtime_certificate"])\n'
        'assert proof["status"]=="PASS_PINNED_CPU_F0_EXECUTION_CONTRACTS" and proof["tests"]==16\n'
        'from paired_f0_owner_transport_v22 import stage_bound_metadata\n'
        'staged=stage_bound_metadata(spec,"/kaggle/input",Path.cwd())\n'
        'out=Path("paired-cpu-original-transport");out.mkdir(exist_ok=False)\n'
        '(out/"result.json").write_text(json.dumps(dict(status="ORIGINAL_METADATA_STAGED",staging=staged,metric_calls=0),indent=2)+"\\n")\n'
        'from paired_cpu_f0_entry_v22 import main\nmain(spec,session_started)')
    folders = []
    for arm in names:
        spec = copy.deepcopy(templates[arm])
        candidate = copy.deepcopy(spec['oracle'])
        fp = dest / (arm.lower() + '-feasibility.json')
        candidate.update(status='BOUND_MATCHED_CPU_RECOVERY_PENDING_SUBMISSION',
            training=plans[arm]['training'], execution=plans[arm]['execution'], matched_plans=plan_pin,
            execution_feasibility=dict(path=str(fp), sha256=sha(fp)),
            source_hashes={**candidate['source_hashes'], **proof['cpu_source_hashes']})
        checked_cpu_overlay(spec['oracle'], candidate, original_plans, plans)
        spec.update(cpu_oracle=candidate, cpu_contract_tests=proof['tests'], cpu_runtime_certificate=proof_pin,
                    entry_source_hashes={**spec['entry_source_hashes'], **proof['cpu_source_hashes']})
        folder = pack(names[arm], 'lquangnhtt', files, entry, spec, timeout=timeout,
                      datasets=accounts[arm]['datasets'], kernels=accounts[arm]['kernels'])
        assert Path(read(folder / 'spec.json')['script']).stat().st_size < 1_000_000
        assert not read(folder / 'spec.json')['gpu']
        folders.append(folder)
    access = dict(jobs=[dict(account='lquangnhtt', folder=str(folders[0]),
                            source_refs=accounts['FGD']['kernels'], datasets=accounts['FGD']['datasets'])],
                  same_inputs_for=list(map(str, folders)), private_only=True, metric_calls=0)
    (dest / 'access-plan.json').write_text(json.dumps(access, indent=2) + '\n')
    record = dict(utc=utc(), status='BOUND_MATCHED_CPU_RECOVERY_PENDING_PRIVATE_PREFLIGHT', documents=docs,
                  folders=list(map(str, folders)), matched_plans=plan_pin, budgets=budgets,
                  original_profile=profile_pin, original_contracts=proof_pin,
                  original_steps=steps, step_seconds_bound=step_bound, setup_seconds_bound=setup_bound,
                  measured_real_io_max_seconds=io_max, projected_session_seconds=projected,
                  timeout_seconds=timeout, scientific_recipe_changed=False,
                  numerical_modules_changed=False, partial_checkpoint_reused=False,
                  model_calls=0, metric_calls=0, new_jobs=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v22/matched CPU recovery bound: full_steps=' + str(steps) + ', timeout_seconds='
             + str(timeout) + ', no new T4; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 bind measured matched CPU F0 recovery',
               'Verify cpu-f0-launch-binding-v1/access-plan.json private inputs; submit each unique CPU '
               'recovery once with the locked full recipe. Keep original pilots and F1/F2 gates.',
               [dest, *folders])
    print(json.dumps({k:record[k] for k in ('status','folders','original_steps','step_seconds_bound',
                                          'projected_session_seconds','timeout_seconds')}), flush=True)


if __name__ == '__main__':
    main()
