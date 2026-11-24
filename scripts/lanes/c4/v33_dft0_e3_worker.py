"""Thin C4 transport for the unchanged C2 native-Sonic trainer and exact resume."""
from argparse import Namespace
import hashlib
import json
from pathlib import Path
import sys
import time


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1048576), b''):
            digest.update(block)
    return digest.hexdigest()


def stage_sources(spec, files, code):
    code.mkdir(exist_ok=False)
    assert set(files) == set(spec['embedded_hashes'])
    for name, body in files.items():
        relative = Path(name)
        assert not relative.is_absolute() and '..' not in relative.parts
        assert hashlib.sha256(body.encode()).hexdigest() == spec['embedded_hashes'][name]
        target = code/relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body)
    sys.path.insert(0, str(code.resolve()))


def execute_train(spec, files, *, code, out, input_root, binding_root, device='cuda:0'):
    """Keep the C2 mechanics, native binding and train() unchanged."""
    import torch
    torch.set_num_threads(2)
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    from validation_worker import mechanics
    from test_iad_nct import run_all as nct_tests
    proof, vae_directory = mechanics(code, device)
    native = nct_tests()
    proof['native_tests'] = native
    proof['all_pass'] = proof['all_pass'] and all(row.get('pass', row.get('pass_', False)) for row in native)
    (out/'mechanics.json').write_text(json.dumps(proof, indent=2)+'\n')
    assert proof['all_pass']
    from bind_latent_release import bind_manifest
    manifest, data_root = bind_manifest(spec['c3_data'], files, input_root, binding_root)
    from src.lanes.c4.baselines.v33_e3_delivery import training_arguments
    from iad.train import train
    arguments = training_arguments(spec, manifest=manifest, data_root=data_root,
                                   vae_dir=vae_directory, output=out)
    assert arguments['latent_source'] == 'sonic' and arguments['no_x'] is True
    return train(Namespace(**arguments))


def main(spec):
    working = Path('/')/'kaggle/working'
    assert working.is_dir()
    started = time.monotonic()
    for name, expected in spec['source_hashes'].items():
        assert sha(name) == expected
    from src.lanes.c4.baselines.v33_e3_delivery import validate_e3_delivery
    from src.lanes.c4.baselines.v33_resume import resume_spec
    delivery = validate_e3_delivery(json.loads(Path(spec['delivery_path']).read_text()))
    contract = delivery['training_contract']
    assert contract == spec['training_contract']
    out = working/delivery['dft0_spec']['output_name']
    out.mkdir(exist_ok=False)
    child = accelerator = runtime = None
    failure = None
    stage = 'GPU_PREFLIGHT'
    plan = spec.get('resume_plan')
    try:
        import torch
        count = torch.cuda.device_count()
        names = [torch.cuda.get_device_name(i) for i in range(count)]
        accelerator = dict(visible_gpu_count=count, requested_gpu_count=2,
            cuda_available=torch.cuda.is_available(), gpu_names=names,
            torch_version=str(torch.__version__), cuda_version=torch.version.cuda,
            python_version=sys.version.split()[0], model_calls=0, training_steps=0)
        (out/'accelerator.json').write_text(json.dumps(accelerator, indent=2)+'\n')
        assert accelerator['cuda_available'] and count == contract['allocated_gpus'] == 2
        assert all('T4' in name for name in names)
        executable = delivery['dft0_spec']
        if plan is not None:
            matches = [p for p in (Path('/')/'kaggle/input').rglob(plan['checkpoint_path'])
                       if p.is_file() and sha(p) == plan['checkpoint_sha256']]
            assert len(matches) == 1, 'Unique own DFT0 checkpoint hash required'
            executable = resume_spec(delivery, plan, matches[0])
            (out/'resume.json').write_text(json.dumps(plan, indent=2)+'\n')
        code = working/'c4-iat-code'
        stage = 'SOURCE_SETUP'
        stage_sources(executable, delivery['intake']['c2_files'], code)
        stage = 'OFFLINE_RUNTIME'
        namespace = {'__name__':'c4_pinned_e3_runtime'}
        body = delivery['intake']['transport_sources']['scripts/lanes/c2/k0_wheel_runtime.py']
        exec(compile(body, 'c4_pinned_e3_runtime.py', 'exec'), namespace)
        runtime = namespace['k0_wheel_runtime'](executable)
        (out/'runtime.json').write_text(json.dumps(runtime, indent=2)+'\n')
        stage = 'MECHANICS_BINDING_AND_TRAIN'
        child = execute_train(executable, delivery['intake']['c2_files'], code=code, out=out,
            input_root=Path('/')/'kaggle/input', binding_root=working/'c4-e3-inputs')
        (out/'c2-worker-result.json').write_text(json.dumps(child, indent=2)+'\n')
        assert child['status'] in {'COMPLETE','RESUME_REQUIRED'} and child['no_x'] is True
        assert child['sources'] == 147 and child['allocated_gpus'] == 2
        assert child['scientific_quality_evaluated'] is False
        assert sha(out/'latest.pt') == child['checkpoint_sha256']
    except BaseException as error:
        failure = error
        (out/'failure.json').write_text(json.dumps(dict(stage=stage,
            exception_type=type(error).__name__, scientific_quality_evaluated=False), indent=2)+'\n')
    ok = failure is None and child is not None
    result = dict(status='COMPLETE_C4_DFT0_SESSION' if ok else 'ERROR_C4_DFT0_SESSION',
        all_pass=ok, source_hashes=spec['source_hashes'], training_contract=contract,
        training_complete=ok and child['status']=='COMPLETE', train_result=child,
        exception_type=type(failure).__name__ if failure else None, stage=stage,
        wall_s=time.monotonic()-started, gpu_h=None, allocated_gpus=2,
        charged_reserved_gpu_hours=contract['server_timeout_s']*2/3600,
        gpu_hours_basis='Full requested session, parent reservations retained',
        accelerator=accelerator, runtime=runtime, resume_plan=plan,
        metric_calls=0, quality_scores_read=False)
    (out/'result.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    if failure is not None:
        raise RuntimeError('Pinned C2 E3 worker failed; preserve checkpoint') from failure
    assert ok
