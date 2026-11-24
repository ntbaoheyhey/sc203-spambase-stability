"""Submit private C2 experiments and the frozen C1-163 transfer eval."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

from account_pool_c2 import c2_guard
from dispatch_io_c2 import exact_ref_before_submit, read_json, write_json
from kaggle_access import quota
from live_capacity_c2 import live_capacity


def submit(api, folder, manifest, image):
    from kagglesdk.kernels.types.kernels_api_service import ApiSaveKernelRequest

    path = folder / 'manifest.json'
    meta = read_json(folder / 'kernel-metadata.json')
    account, ref = manifest['account'], manifest['kernel_ref']
    c2_guard(account, ref)
    transfer = manifest.get('ext_request') == 'SC203-20261122-C2'
    selector = manifest.get('selector_request') == 'SC203-20261122-FILEONLY-R1-C2'
    primary = manifest.get('primary_request') == 'C1-171'
    pr5 = manifest.get('pr5_timing_request') == 'C1-190'
    if pr5:
        from package_pr5_timing import validate_job
        validate_job(folder, manifest, meta, image)
    scopes = ('POOL_TRAIN', 'DEV_FIT', 'POOL_TRAIN+DEV_FIT')
    if (manifest['status'] != 'PREPARED' or (manifest['data_scope'] not in scopes and not
            ((transfer and manifest['data_scope'] == 'EXT') or ((selector or pr5) and manifest['data_scope'] == 'VAL_SELECTOR')
             or (primary and manifest['data_scope'] == 'VAL_PRIMARY')))
            or meta['id'] != ref or meta['title'] != ref.split('/')[1] or not meta['is_private']
            or meta['competition_sources'] or meta['enable_internet']
            or (not pr5 and set(meta['dataset_sources']) - {'lquangnhtt/sc203-v25-analysis-wheels'})):
        raise ValueError('Expected a fresh private offline experiment in the authorized C2 scope')
    if subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip() != 'lane/c2-method-b':
        raise ValueError('Wrong lane worktree')
    source = (folder / 'run.py').read_text()
    if hashlib.sha256(source.encode()).hexdigest() != manifest['script_sha256']:
        raise ValueError('Packaged script differs from its experiment manifest')
    gpu = meta['enable_gpu']
    active = live_capacity(account, api)
    if active['gpu' if gpu else 'cpu'] >= (2 if gpu else 5):
        raise RuntimeError('Account already at its live resource limit, including queued sessions')
    existing, _ = exact_ref_before_submit(account, ref)
    if existing is not None:
        raise RuntimeError('Ref already exists (' + existing + '); no new version submitted')
    duration = manifest['timeout_s']
    available = quota(api)['available_hours']
    if not 0 < duration <= 39600 or (gpu and available * 3600 < duration):
        raise RuntimeError('Insufficient available session time for this experiment')
    if pr5:
        from account_pool_c2 import metadata
        for kind in ('kernel', 'dataset'):
            for input_ref in meta[kind + '_sources']:
                mounted = metadata(api, kind, input_ref)
                if not mounted['private'] or mounted['version'] != manifest['input_versions'][input_ref]:
                    raise ValueError('C1-190 private input version differs: ' + input_ref)
    if transfer or selector or primary:
        from account_pool_c2 import metadata
        from frozen_training import read_spec
        from package_ext_hc1 import CHECKPOINT
        _, spec = read_spec(source)
        if selector:
            from package_selector import DESIGN, MODELS, ROW_ROSTER_SHA
            if (spec['design_commit'] != DESIGN or spec['roster_sha256'] != ROW_ROSTER_SHA
                    or tuple(spec['models']) != MODELS or spec['split'] not in ('DEV_FIT','VAL_SELECTOR')):
                raise ValueError('Unexpected selector design or source population')
            purpose = spec.get('selector_purpose')
            if purpose or manifest.get('selector_purpose'):
                if (purpose not in ('quality', 'timing_only') or manifest.get('selector_purpose') != purpose
                        or spec['split'] != 'VAL_SELECTOR' or spec['input_manifest'] != manifest.get('input_manifest')):
                    raise ValueError('Selector purpose or upstream differs from its original package')
                if purpose == 'timing_only':
                    from package_selector import validate_timing_release
                    validate_timing_release(spec, manifest['input_manifest']['sha256'], image)
        entry = 'main_selector' if selector else 'main_ext_hc1'
        if primary:
            from package_selector import EVAL_SHA
            if (spec['split'] != 'VAL_PRIMARY' or spec.get('selection_release') != 'C1-171'
                    or spec['roster_sha256'] != EVAL_SHA or list(spec['models']) != ['htdemucs']
                    or spec['arm_names'] != {'htdemucs':'IAD_PLABELS_VSTEM_SONIC_w0500'}):
                raise ValueError('Held-out VAL accepts the registered frozen primary only')
            entry = 'main_val_primary'
        if transfer and spec.get('resume_ref') and spec.get('origin_export_sha256'):
            entry = 'main_ext_resume'
        if (spec['split'] != manifest['data_scope'] or spec['system']['checkpoint_sha256'] != CHECKPOINT
                or spec['system']['w'] != 0.5 or spec['input_versions'] != manifest['input_versions']
                or not source.rstrip().endswith(entry+'(SPEC,FILES)')):
            raise ValueError('Unexpected frozen H-C1 package')
        for input_ref, version in spec['input_versions'].items():
            mounted = metadata(api, 'kernel', input_ref)
            if not mounted['private'] or mounted['version'] != version:
                raise ValueError('Mounted version differs from the shared private locator: ' + input_ref)
    c2_guard(account, ref)
    if shutil.disk_usage(Path.cwd()).free < 50_000_000_000:
        raise RuntimeError('Less than 50 GB available')
    request = ApiSaveKernelRequest()
    request.slug, request.new_title = ref, meta['title']
    request.text, request.language, request.kernel_type = source, 'python', 'script'
    request.is_private, request.enable_gpu, request.enable_internet = True, gpu, False
    request.docker_image, request.docker_image_pinning_type = image, 'original'
    if gpu:
        request.machine_shape = 'NvidiaTeslaT4'
    request.kernel_data_sources = meta['kernel_sources']
    request.dataset_data_sources = meta['dataset_sources']
    request.session_timeout_seconds = duration
    manifest.update(status='SUBMITTING', start_utc=datetime.now(timezone.utc).isoformat())
    write_json(path, manifest)
    try:
        with api.build_kaggle_client() as client:
            saved = client.kernels.kernels_api_client.save_kernel(request)
    except Exception:
        raise RuntimeError('Save response unavailable; reconcile the ref before further action') from None
    if saved.error or saved.invalid_kernel_sources or saved.invalid_dataset_sources:
        manifest.update(status='SUBMISSION_REJECTED', failure_cause=str(saved.error),
                        invalid_kernel_sources=list(saved.invalid_kernel_sources))
    elif (saved.ref or ref).removeprefix('/code/') != ref:
        raise RuntimeError('Unexpected returned kernel ref; reconcile before further action')
    else:
        manifest.update(status='SUBMITTED', version=saved.version_number, kernel_id=saved.kernel_id)
    write_json(path, manifest)
    print(json.dumps({k: manifest.get(k) for k in ('kernel_ref', 'status', 'version', 'failure_cause')}), flush=True)
    from record_run_v34 import record_run
    record_run(Path.cwd(), folder, manifest)
    if manifest['status'] != 'SUBMITTED':
        raise RuntimeError('Kaggle rejected this experiment')
