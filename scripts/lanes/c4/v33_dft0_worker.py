"""Execute the exact C2 worker with a byte-bound C4 no-X spec on Kaggle."""
import hashlib
import json
from pathlib import Path
import sys
import time


def main(spec):
    assert (Path('/')/'kaggle/working').is_dir()
    started = time.perf_counter()
    for name, expected in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == expected
    from src.lanes.c4.baselines.v33_dft0_delivery import validate_delivery
    delivery = validate_delivery(json.loads(Path(spec['delivery_path']).read_text()))
    contract = delivery['training_contract']
    assert spec['training_contract'] == contract
    out = Path(delivery['dft0_spec']['output_name'])
    out.mkdir(exist_ok=False)
    import torch
    count = torch.cuda.device_count()
    names, errors = [], []
    for index in range(count):
        try:
            names.append(torch.cuda.get_device_name(index))
        except Exception as error:
            errors.append(dict(index=index, exception_type=type(error).__name__))
    accelerator = dict(visible_gpu_count=count, requested_gpu_count=contract['allocated_gpus'],
        cuda_available=torch.cuda.is_available(), gpu_names=names, device_errors=errors,
        torch_version=str(torch.__version__), cuda_version=torch.version.cuda,
        python_version=sys.version.split()[0], model_calls=0, training_steps=0,
        scope='Actual device visibility before C2 runtime setup/model execution')
    (out/'accelerator.json').write_text(json.dumps(accelerator, indent=2)+'\n')
    assert accelerator['cuda_available'] and not errors, 'CUDA unavailable; inspect accelerator.json'
    assert count == len(names) == contract['allocated_gpus'] == 2, 'Expected two actual visible T4s; inspect accelerator.json'
    assert all('T4' in name for name in accelerator['gpu_names'])
    # Verify all sixteen C/X files remotely before any model call; no audio output.
    from v33_stage8_verify_worker import main as verify_stage
    verify_stage(dict(spec, binding=delivery['stage8_binding']))
    (out/'stage8-verify.json').write_bytes(Path('c4-v33-stage8-verify/result.json').read_bytes())
    namespace = {'__name__':'c4_pinned_c2_worker', '__file__':'c4_pinned_c2_worker.py'}
    exec(compile(delivery['c2_worker_source'], namespace['__file__'], 'exec'), namespace)
    failure = None
    try:
        namespace['main'](delivery['dft0_spec'], delivery['c2_files'])
    except BaseException as error:
        failure = error
    out.mkdir(exist_ok=True)
    child_path = out/'result.json'
    child = json.loads(child_path.read_text()) if child_path.is_file() else None
    if child_path.exists():
        child_path.rename(out/'c2-worker-result.json')
    session_ok = failure is None and child is not None and child.get('status') in {'COMPLETE','RESUME_REQUIRED'}
    if session_ok:
        assert child['no_x'] is True and child['allocated_gpus'] == 2
        assert child['scientific_quality_evaluated'] is False
        checkpoint = out/'latest.pt'
        value = hashlib.sha256()
        with checkpoint.open('rb') as stream:
            for chunk in iter(lambda:stream.read(1048576),b''):value.update(chunk)
        assert value.hexdigest() == child['checkpoint_sha256']
    result = dict(status='COMPLETE_C4_DFT0_SESSION' if session_ok else 'ERROR_C4_DFT0_SESSION',
        all_pass=session_ok, source_hashes=spec['source_hashes'], training_contract=contract,
        training_complete=session_ok and child['status']=='COMPLETE', train_result=child,
        exception_type=type(failure).__name__ if failure is not None else None,
        wall_s=time.perf_counter()-started, gpu_h=None, allocated_gpus=2,
        charged_reserved_gpu_hours=contract['server_timeout_s']*2/3600,
        gpu_hours_basis='Full requested server reservation, not measured session time',
        accelerator=accelerator,
        metric_calls=0, quality_scores_read=False)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    if failure is not None:
        raise RuntimeError('Pinned C2 worker failed; preserve private outputs and checkpoint') from failure
    assert session_ok
