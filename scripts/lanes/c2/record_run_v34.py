"""Maintain one experimental RUNS.csv row per Kaggle ref."""
import csv
import fcntl
import hashlib
import json
import os
import subprocess
from pathlib import Path
import tempfile


def failed_device_count(folder):
    preflight = folder/'collected/iad-train/gpu_preflight.json'
    if preflight.is_file():
        return json.loads(preflight.read_text()).get('device_count')
    path = folder/'kernel.log'
    if path.is_file():
        try:
            for row in json.loads(path.read_text()):
                if 'IAD_GPU_PREFLIGHT' in row.get('data',''):
                    return json.loads(row['data']).get('device_count')
        except (TypeError, ValueError, KeyError):
            pass
    return None


def ext_allocation_failure(folder, result):
    preflight = folder/'collected/iad-train/gpu_preflight.json'
    outcome = preflight.with_name('result.json')
    if result.get('stage') != 'runtime' or not preflight.is_file() or not outcome.is_file():
        return None
    probe = json.loads(preflight.read_bytes())
    failure = json.loads(outcome.read_bytes())
    if (failure.get('status') != 'ERROR_GPU_ALLOCATION' or failure.get('stage') != 'GPU_PREFLIGHT'
            or probe.get('pass') is not False):
        return None
    return dict(status=failure['status'], cuda_devices=probe['device_count'],
                allocation_check_s=failure['wall_s'], worker_wall_s=result['wall_s'],
                n_ready=0, reused=0, render_gpu_hours=0)


def record_run(root, folder, manifest):
    if manifest.get('authority_path') != 'docs/lanes/c2/REQUEST_C2_v34.md':
        return
    root = Path(root)
    folder = root / folder
    result_path = folder/'collected'/manifest['result_path']
    result = json.loads(result_path.read_text()) if result_path.is_file() else {}
    job = folder.name
    gpu = json.loads((folder/'kernel-metadata.json').read_text())['enable_gpu']
    status = result.get('status',manifest['status'])
    details = {k:result[k] for k in ('n_sources','n_pairs','n_rows','step','sources','x_source',
                                      'n_train','n_dev_fit','unit_tests','separator_calls','separator_seconds','control_smoke',
                                      'full_minus_control_loss','selection_basis','selected_w','pending_eligibility',
                                      'focus_minus_frozen_e3','xband_selected','focus_contributions','focus_both_higher_sources',
                                      'recovery_gain','all_five_sources','pq_adjustment','focus_matched_quality','focus_xband_kl',
                                      'mean_abs_gate_shift_pp','focus_quality_pq_adjustment','focus_off_quality','focus_joint_visqol',
                                      'common_pq_draws','n_ready','reused','checks_passed','n_paired_rows','n_tracks_with_seven_paired')
               if k in result}
    if status == 'COMPLETE_HC1_RENDER' and result.get('split') == 'DEV_FIT':
        for comparison in ('off_vs_s_float', 'on_vs_frozen_render'):
            details[comparison + '_max_abs'] = max(row[comparison]['max_abs'] for row in result['details'])
    if status == 'COMPLETE_W0_REFERENCE':
        for name, values in result['panels']['DEV_FIT32']['comparisons'].items():
            details[name] = {k: values[k] for k in ('mean_clip_rms', 'max_abs', 'pairs_above_one_lsb')}
    count = result.get('n_sources', result.get('sources', manifest.get('planned_sources','')))
    val_study = bool(manifest.get('selector_request') or manifest.get('primary_request') or manifest.get('pr5_timing_request'))
    if val_study:
        count = result.get('n_sources', 0)
        if not result:
            details.update(n_ready=0, n_paired_rows=0)
    if manifest.get('primary_request') == 'C1-171' and result:
        from primary_coverage import primary_coverage
        try:
            details['held_out_coverage'] = primary_coverage([folder])
        except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
            # A reporting dependency can be recovered after collecting the original artifacts.
            details['held_out_coverage'] = dict(status='UNAVAILABLE', reason=str(error))
    if 'n_train' in result and 'n_dev_fit' in result:
        count = result['n_train'] + result['n_dev_fit']
    if status == 'ERROR_GPU_ALLOCATION':
        count = 0
        details.update(train_steps=result.get('train_steps',0))
    hours, basis = '', ''
    if not gpu:
        hours, basis = 0, 'CPU session'
    elif status == 'ERROR_GPU_ALLOCATION' and failed_device_count(folder) == 0:
        hours, basis = 0, 'No CUDA device was allocated'
    elif 'wall_s' in result and (status.startswith('COMPLETE') or status in (
            'RESUME_REQUIRED','PARTIAL_RENDER','SELECTOR_PREFLIGHT_MISMATCH')):
        devices = result.get('allocated_gpus',2)
        hours, basis = round(result['wall_s']*devices/3600,6), f'Measured worker wall seconds x {devices} allocated GPUs'
    if result and status.startswith('ERROR') and status != 'ERROR_GPU_ALLOCATION':
        progress_path = folder/'collected/iad-render-runtime/progress.json'
        groups = json.loads(progress_path.read_text())['segments'] if progress_path.is_file() else []
        count = len({s for group in groups for s in group['sources']}) if groups else ''
    if manifest.get('ext_preflight'):
        details = manifest['ext_preflight']
        count, status = 0, details['status']
        hours, basis = manifest['gpu_hours'], manifest['gpu_hours_basis']
    if manifest.get('pr5_timing_request') == 'C1-190':
        details = manifest.get('pr5_timing', {'n_ready': 0})
        count, status = details.get('n_sources', 0), details.get('status', manifest['status'])
        if details.get('allocation_check_gpu_hours') is not None:
            hours = manifest['gpu_hours']
            basis = 'Measured allocation check' + (' and PR5 worker GPU-hours' if 'pr5_gpu_hours' in details else ' only')
        preflight = folder/'collected/selector_pr5/hardware_check.json'
        if preflight.is_file() and (not result_path.is_file() or details.get('started_pr5') is False):
            result_path = preflight
    rel = str(result_path.relative_to(root))
    package = str((folder/'run.py').relative_to(root))
    package_pin = subprocess.check_output(
        ['git','log','-1','--format=%H','--',package],cwd=root,text=True).strip()
    if package_pin and manifest.get('original_prepared_ref'):
        prior = subprocess.check_output(['git','show',package_pin + ':' + package],cwd=root)
        if hashlib.sha256(prior).hexdigest() != manifest['script_sha256']:
            package_pin = ''
    config = 'Numerical code ' + manifest['code_commit']
    if not package_pin and manifest.get('script_sha256'):
        config = f"Base {manifest['code_commit']}, packaged script SHA256 {manifest['script_sha256']}"
    new = dict(id=job, claim_id=manifest['claim_id'], n_sources=count, purpose=manifest['purpose'],
               config=config, commit=package_pin or manifest['code_commit'], dataset=manifest['data_scope'],
               main_metrics=json.dumps(details,ensure_ascii=False) if details else '', gpu_hours=hours,
               gpu_hours_basis=basis, status=status, kaggle_ref=manifest['kernel_ref'], result_path=rel)
    target = root/'outputs/lanes/c2/RUNS.csv'
    with (root/'.qa/c2/runs.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        with target.open(newline='') as stream:
            reader = csv.DictReader(stream)
            fields, rows = reader.fieldnames,list(reader)
        for i,old in enumerate(rows):
            if old['id']==job:
                new['purpose'] = old['purpose'] or new['purpose']
                if not result and old['n_sources'] and not val_study:
                    new['n_sources'] = old['n_sources']
                if status == 'ERROR_GPU_ALLOCATION' and not basis:
                    new['gpu_hours'], new['gpu_hours_basis'] = old['gpu_hours'],old['gpu_hours_basis']
                rows[i]=new
                break
        else:
            rows.append(new)
        with tempfile.NamedTemporaryFile('w',dir=target.parent,newline='',delete=False) as stream:
            writer=csv.DictWriter(stream,fields)
            writer.writeheader()
            writer.writerows(rows)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(stream.name,target)
