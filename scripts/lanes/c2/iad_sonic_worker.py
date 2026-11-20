"""Train the paired practical-latent arm from C3's native NCT release."""
import hashlib
import json
from pathlib import Path
import sys
import time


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
    try:
        for name,body in files.items():
            relative=Path(name)
            assert not relative.is_absolute() and '..' not in relative.parts
            assert hashlib.sha256(body.encode()).hexdigest()==spec['embedded_hashes'][name]
            target=code/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(body)
        sys.path.insert(0,str(code));stage='GPU_PREFLIGHT';gpu_preflight()
        stage='OFFLINE_RUNTIME';runtime=k0_wheel_runtime(spec)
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
        stage='TRAIN';result=train(Namespace(**args))
        result.update(wall_worker_seconds=time.monotonic()-started,runtime=runtime)
    except Exception as error:
        result=dict(status='ERROR',stage=stage,error_type=type(error).__name__,error=str(error),
            wall_s=time.monotonic()-started,scientific_quality_evaluated=False)
        (out/'failure.json').write_text(json.dumps(result,indent=2)+'\n')
        if not (out/'result.json').exists():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
        raise
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)
