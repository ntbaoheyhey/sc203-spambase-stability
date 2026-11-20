"""Train the paired practical-latent arm from C3's native NCT release."""
import hashlib
import json
from pathlib import Path
import sys
import time
import tempfile


def sonic_input(relative,expected_hash):
    from iad.data import file_hash
    matches=[path for path in (Path('/')/'kaggle'/'input').glob('**/'+relative)
             if file_hash(path)==expected_hash]
    if len(matches)!=1:
        raise ValueError('Expected exactly one hash-bound mounted input: '+relative)
    return matches[0]


def main_sonic(spec,files):
    working=Path('/')/'kaggle'/'working';assert working.is_dir()
    out=working/'iad-train';out.mkdir(exist_ok=True)
    code=working/'iad-code';code.mkdir(exist_ok=False)
    started=time.monotonic();stage='SOURCE_SETUP'
    vocal_runtime = None
    try:
        for name,body in files.items():
            relative=Path(name)
            assert not relative.is_absolute() and '..' not in relative.parts
            assert hashlib.sha256(body.encode()).hexdigest()==spec['embedded_hashes'][name]
            target=code/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(body)
        sys.path.insert(0,str(code));stage='GPU_PREFLIGHT';gpu_preflight()
        stage='OFFLINE_RUNTIME';runtime=k0_wheel_runtime(spec)
        if spec.get('separator'):
            stage = 'VOCAL_RUNTIME'
            vocal_runtime = tempfile.TemporaryDirectory(prefix='iad-vocal-runtime-')
            install_vocal_runtime(spec['separator'], Path(vocal_runtime.name), sonic_input)
        (out/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n')
        import torch
        torch.set_num_threads(2)
        torch.backends.cuda.matmul.allow_tf32=True
        torch.backends.cudnn.allow_tf32=True
        from validation_worker import mechanics
        from test_iad_nct import run_all as nct_tests
        stage='MECHANICS'
        proof,vae_directory=mechanics(code,'cuda:0')
        native=nct_tests()
        proof['native_tests']=native
        proof['all_pass']=proof['all_pass'] and all(row.get('pass',row.get('pass_',False)) for row in native)
        (out/'mechanics.json').write_text(json.dumps(proof,indent=2)+'\n')
        assert proof['all_pass']
        stage='NCT_INPUT_BINDING';data=spec['c3_data']
        from bind_latent_release import bind_manifest
        manifest,data_root=bind_manifest(data,files,Path('/')/'kaggle'/'input',working/'iad-inputs')
        from argparse import Namespace
        from iad.train import train
        args=dict(spec['recipe'],manifest=str(manifest),manifest_sha256=data['result_sha256'],
            split_lock_sha256=data['split_lock_sha256'],latent_contract_sha256=data['contract_sha256'],
            data_root=str(data_root),vae_dir=str(vae_directory),output=str(out),code_commit=spec['code_commit'])
        assert args['latent_source']=='sonic'
        resume=spec.get('resume')
        if resume:
            checkpoint=sonic_input('iad-train/latest.pt',resume['checkpoint_sha256'])
            args.update(resume=str(checkpoint),resume_sha256=resume['checkpoint_sha256'])
        else:
            assert args.get('resume') is None and args.get('resume_sha256') is None
        smoke = None
        if spec.get('smoke_steps') and not resume:
            import unittest
            from test_iad_attribution import AttributionControls
            stage = 'ATTRIBUTION_UNIT_TESTS'
            checks = unittest.TextTestRunner(verbosity=2).run(
                unittest.defaultTestLoader.loadTestsFromTestCase(AttributionControls))
            if not checks.wasSuccessful():
                raise RuntimeError('Attribution unit tests failed')
            stage = 'IAD_S_TRAIN_SMOKE'
            small = dict(args, steps=spec['smoke_steps'], save_every=1, probe_sources=2,
                         session_seconds=600, output=str(working/'iad-s-smoke'))
            observed = train(Namespace(**small))
            if (observed['status'] != 'COMPLETE' or observed['step'] != small['steps']
                    or observed['architecture']['trainable_parameters'] != spec['trainable_parameters']):
                raise ValueError('IAD-S smoke did not finish the matched adapter recipe')
            smoke = dict(step=observed['step'], trainable_parameters=spec['trainable_parameters'],
                         unit_tests=checks.testsRun, fixed_probe=observed['fixed_probe_after']['mean_loss'])
            (out/'control_smoke.json').write_text(json.dumps(smoke, indent=2)+'\n')
        stage='TRAIN';result=train(Namespace(**args))
        if smoke is not None:
            result['control_smoke'] = smoke
        if spec.get('smoke_steps') or spec.get('recipe', {}).get('x_source'):
            result['wall_s'] = time.monotonic()-started
        result.update(wall_worker_seconds=time.monotonic()-started,runtime=runtime)
    except Exception as error:
        result=dict(status='ERROR',stage=stage,error_type=type(error).__name__,error=str(error),
            wall_s=time.monotonic()-started,scientific_quality_evaluated=False)
        (out/'failure.json').write_text(json.dumps(result,indent=2)+'\n')
        if not (out/'result.json').exists():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
        raise
    finally:
        if vocal_runtime is not None:
            vocal_runtime.cleanup()
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)
