"""Execute unchanged C2 full E2 with a separately bound C4 continuation input."""
import hashlib
import json
from pathlib import Path
import sys
import time


def sha(path):
    result = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1048576), b''):
            result.update(block)
    return result.hexdigest()


def main(spec):
    assert (Path('/')/'kaggle/working').is_dir()
    started = time.perf_counter()
    for name, expected in spec['source_hashes'].items():
        assert sha(name) == expected
    from src.lanes.c4.baselines.v33_dft0_delivery import validate_delivery
    from src.lanes.c4.baselines.v33_resume import resume_spec
    delivery = validate_delivery(json.loads(Path(spec['delivery_path']).read_text()))
    contract = delivery['training_contract']; assert contract == spec['training_contract']
    out = Path(delivery['dft0_spec']['output_name']); out.mkdir(exist_ok=False)
    import torch
    count = torch.cuda.device_count(); names = []; errors = []
    for index in range(count):
        try:
            names.append(torch.cuda.get_device_name(index))
        except Exception as error:
            errors.append(dict(index=index, exception_type=type(error).__name__))
    accelerator = dict(visible_gpu_count=count, requested_gpu_count=contract['allocated_gpus'],
        cuda_available=torch.cuda.is_available(), gpu_names=names, device_errors=errors,
        torch_version=str(torch.__version__), cuda_version=torch.version.cuda,
        python_version=sys.version.split()[0], model_calls=0, training_steps=0)
    (out/'accelerator.json').write_text(json.dumps(accelerator, indent=2)+'\n')
    assert accelerator['cuda_available'] and not errors and count == len(names) == contract['allocated_gpus'] == 2
    assert all('T4' in name for name in names)
    from v33_pool_verify_worker import main as verify_pool
    verify_pool(dict(spec, binding=delivery['stage_binding']))
    (out/'pool-verify.json').write_bytes(Path('c4-v33-pool-verify/result.json').read_bytes())
    executable = delivery['dft0_spec']; plan = spec.get('resume_plan')
    if plan is not None:
        matches = [p for p in (Path('/')/'kaggle/input').rglob(plan['checkpoint_path'])
                   if p.is_file() and sha(p) == plan['checkpoint_sha256']]
        assert len(matches) == 1, 'Unique own DFT0 checkpoint hash is required'
        executable = resume_spec(delivery, plan, matches[0])
        (out/'resume.json').write_text(json.dumps(plan, indent=2)+'\n')
    namespace = {'__name__':'c4_pinned_c2_worker', '__file__':'c4_pinned_c2_worker.py'}
    exec(compile(delivery['c2_worker_source'], namespace['__file__'], 'exec'), namespace)
    failure = None
    try:
        namespace['main'](executable, delivery['c2_files'])
    except BaseException as error:
        failure = error
    child_path = out/'result.json'
    child = json.loads(child_path.read_text()) if child_path.is_file() else None
    if child_path.exists():
        child_path.rename(out/'c2-worker-result.json')
    ok = failure is None and child is not None and child.get('status') in {'COMPLETE', 'RESUME_REQUIRED'}
    if ok:
        assert child['no_x'] is True and child['allocated_gpus'] == 2 and child['sources'] == 64
        assert child['scientific_quality_evaluated'] is False and sha(out/'latest.pt') == child['checkpoint_sha256']
    result = dict(status='COMPLETE_C4_DFT0_SESSION' if ok else 'ERROR_C4_DFT0_SESSION',
        all_pass=ok, source_hashes=spec['source_hashes'], training_contract=contract,
        training_complete=ok and child['status']=='COMPLETE', train_result=child,
        exception_type=type(failure).__name__ if failure else None,
        wall_s=time.perf_counter()-started, gpu_h=None, allocated_gpus=2,
        charged_reserved_gpu_hours=contract['server_timeout_s']*2/3600,
        gpu_hours_basis='Full requested session, parent reservations retained',
        accelerator=accelerator, resume_plan=plan, metric_calls=0, quality_scores_read=False)
    (out/'result.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    if failure is not None:
        raise RuntimeError('Pinned C2 full E2 worker failed; preserve checkpoint') from failure
    assert ok
