"""Kaggle CPU validation of NCT transport, without real-data inference or metrics."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time


def main_consumer(spec, files):
    working=Path('/')/'kaggle'/'working'
    assert working.is_dir(), 'Kaggle only'
    out=working/'iad-consumer';out.mkdir(exist_ok=False)
    code=working/'iad-code';code.mkdir(exist_ok=False)
    started=time.monotonic();stage='SOURCE_SETUP'
    try:
        for name,body in files.items():
            relative=Path(name)
            assert not relative.is_absolute() and '..' not in relative.parts
            assert hashlib.sha256(body.encode()).hexdigest()==spec['embedded_hashes'][name]
            path=code/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(body)
        sys.path.insert(0,str(code))
        stage='OFFLINE_RUNTIME'
        runtime=k0_wheel_runtime(spec)
        (out/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n')
        import torch
        torch.set_num_threads(2)
        from test_iad import run_all as base_tests
        from test_iad_render import run_all as render_tests
        from test_iad_nct import run_all as nct_tests, consume_release
        stage='SYNTHETIC_TESTS'
        tests=base_tests()+render_tests()+nct_tests()
        (out/'tests.json').write_text(json.dumps(tests,indent=2)+'\n')
        assert all(row.get('pass',row.get('pass_',False)) for row in tests), 'Inspect tests.json'
        stage='REAL_NCT_CONSUMER'
        data=spec['c3_data']
        candidates=[path for path in (Path('/')/'kaggle'/'input').rglob('c3-v33-latents/result.json')
                    if hashlib.sha256(path.read_bytes()).hexdigest()==data['result_sha256']]
        assert len(candidates)==1, 'Expected exact C3 NCT release'
        from iad.data import load_manifest
        manifest=load_manifest(candidates[0],data['result_sha256'],'POOL_TRAIN',candidates[0].parent,
            latent_source='sonic',split_lock_sha256=data['split_lock_sha256'],
            contract_sha256=data['contract_sha256'])
        consumer=consume_release(manifest)
        assert consumer['n_sources']==consumer['n_rows']==8
        result=dict(status='COMPLETE_IAD_NCT_CONSUMER',all_pass=True,tests=tests,consumer=consumer,
                    runtime=runtime,wall_s=time.monotonic()-started,gpu_hours=0,
                    code_commit=spec['code_commit'],real_data_model_calls=0,quality_metrics_computed=0)
    except Exception as error:
        result=dict(status='ERROR',stage=stage,error=repr(error),wall_s=time.monotonic()-started)
        (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
        raise
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)
