"""Read a real hash-bound checkpoint on Kaggle CPU without audio inference."""
import hashlib
import json
from pathlib import Path
import sys
import time


def main_checkpoint(spec,files):
    working=Path('/')/'kaggle'/'working';assert working.is_dir()
    out=working/'iad-checkpoint';out.mkdir(exist_ok=False)
    code=working/'iad-code';code.mkdir(exist_ok=False)
    started=time.monotonic();stage='SOURCE_SETUP'
    try:
        for name,body in files.items():
            relative=Path(name)
            assert not relative.is_absolute() and '..' not in relative.parts
            assert hashlib.sha256(body.encode()).hexdigest()==spec['embedded_hashes'][name]
            path=code/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(body)
        sys.path.insert(0,str(code));stage='OFFLINE_RUNTIME'
        runtime=k0_wheel_runtime(spec)
        import torch
        torch.set_num_threads(2)
        from iad.render import load_render_checkpoint
        from iad.data import file_hash
        stage='CHECKPOINT_BINDING'
        paths=[path for path in (Path('/')/'kaggle'/'input').glob('**/iad-train/latest.pt')
               if file_hash(path)==spec['checkpoint_sha256']]
        assert len(paths)==1
        vae=list((Path('/')/'kaggle'/'input').glob('**/runtime/vae/vae/config.json'))
        assert len(vae)==1
        # Only the byte-pinned checkpoint produced by this lane is deserialized.
        state=torch.load(paths[0],map_location='cpu',weights_only=False)
        assert state['schema']==1 and state['step']==spec['step']
        assert state['recipe']==spec['recipe']
        assert state['progress']['initial_probe']==spec['fixed_probe_before']
        assert len(state['rng_cuda'])==2
        stage='RENDER_LOADER'
        model,recipe,step=load_render_checkpoint(paths[0],spec['checkpoint_sha256'],vae[0].parent,'cpu')
        actual=model.learned_state();expected=state['learned']
        assert actual.keys()==expected.keys()
        assert all(torch.equal(actual[key],tensor) and bool(torch.isfinite(tensor).all())
                   for key,tensor in expected.items())
        assert recipe==spec['recipe'] and step==spec['step']
        assert model.architecture()==recipe['architecture']
        stage='OPTIMIZER_LOADER'
        optimizer=torch.optim.AdamW(model.trainable_parameters(),lr=recipe['lr'],weight_decay=0)
        optimizer.load_state_dict(state['optimizer'])
        tensor_count=0
        for values in optimizer.state.values():
            for value in values.values():
                if torch.is_tensor(value):
                    assert bool(torch.isfinite(value).all());tensor_count+=1
        assert len(optimizer.state)>0 and tensor_count>0
        scaler=torch.amp.GradScaler('cpu',enabled=False);scaler.load_state_dict(state['scaler'])
        result=dict(status='COMPLETE_IAD_CHECKPOINT_READBACK',all_pass=True,step=step,
            checkpoint_sha256=spec['checkpoint_sha256'],learned_tensor_count=len(expected),
            learned_parameters=sum(t.numel() for t in expected.values()),
            render_loader_exact=True,optimizer_tensors_finite=tensor_count,
            fixed_probe_unchanged=True,cuda_rng_states_retained=2,
            gpu_resume_executed=False,real_data_model_calls=0,quality_metrics_computed=0,
            code_commit=spec['code_commit'],runtime=runtime,wall_s=time.monotonic()-started,gpu_hours=0)
    except Exception as error:
        result=dict(status='ERROR',stage=stage,error=repr(error),wall_s=time.monotonic()-started)
        (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
        raise
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)
