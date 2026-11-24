"""K5: change only Euler's grid and interval widths in a pinned method copy."""
import ast
import hashlib
import inspect
from pathlib import Path
import textwrap
import types


def method_source(model_source):
    nodes=[n for n in ast.walk(ast.parse(model_source))
           if isinstance(n,ast.FunctionDef) and n.name=='inference_flow']
    assert len(nodes)==1
    n=nodes[0]
    return textwrap.dedent('\n'.join(model_source.splitlines()[n.lineno-1:n.end_lineno])+'\n')


def scheduled_source(model_source):
    source=method_source(model_source)
    old=('    timesteps = torch.linspace(1.0,0.0,num_inference_steps+1)\n'
         '    dt = timesteps[0] - timesteps[1]\n'
         '    timesteps = timesteps[:-1] #so that we avoid taking a timestep of 1.0\n')
    loop='    for i, t in enumerate(timesteps):\n'
    assert source.count(old)==source.count(loop)==1
    source=source.replace(old,'    timesteps, step_sizes = v26_steps(num_inference_steps, self._v26_mesh)\n')
    source=source.replace(loop,loop+'        dt = step_sizes[i]\n')
    ast.parse(source)
    return source


def schedule_steps(n,mesh):
    assert Path('/kaggle/input').exists(),'Numerical work stays on Kaggle'
    import torch
    assert isinstance(n,int) and n>0 and mesh in ['U10','T10','R10']
    if mesh=='U10':
        t=torch.linspace(1.0,0.0,n+1)
        # Preserve the original constant FP32 dt, including its roundoff.
        return t[:-1],(t[0]-t[1]).repeat(n)
    q=torch.linspace(1.0,0.0,n+1,dtype=torch.float64)
    t=(torch.sqrt(1+8*q)-1)/2 if mesh=='T10' else 1-(torch.sqrt(1+8*(1-q))-1)/2
    t=t.float();t[0]=1.;t[-1]=0.
    dt=t[:-1]-t[1:]
    assert torch.isfinite(t).all() and (dt>0).all()
    return t[:-1],dt


def bind_scheduled(original,source,model):
    namespace=dict(inspect.unwrap(original).__globals__,v26_steps=schedule_steps)
    exec(compile(source,'<v26-scheduled-flow>','exec'),namespace)
    return types.MethodType(namespace['inference_flow'],model)


def infer_scheduled(engine,audio,item,config,mesh,source):
    assert Path('/kaggle/input').exists()
    assert config.solver=='Euler' and config.steps==10 and config.guidance==1
    assert config.skip_redundant and config.stitch=='fix' and not config.amp and not config.vae_fp16
    engine.load();model=engine.model;original=model.inference_flow
    assert not hasattr(model,'_v26_mesh')
    old_forward=model.transformer.forward;calls=[]
    def counted(*args,**kwargs):
        calls.append(float(kwargs['timestep'].item()))
        return old_forward(*args,**kwargs)
    model._v26_mesh=mesh
    try:
        model.inference_flow=bind_scheduled(original,source,model)
        model.transformer.forward=counted
        wave,record=engine.infer(audio,item,config)
    finally:
        model.inference_flow=original
        model.transformer.forward=old_forward
        del model._v26_mesh
    t,dt=schedule_steps(config.steps,mesh)
    assert len(calls)==config.steps and calls==t.tolist() and record['n_chunks']==1
    record.update(mesh=mesh,nfe=len(calls),timesteps=calls,step_widths=dt.tolist(),sum_dt=float(dt.sum()),
                  method_patch_sha256=hashlib.sha256(source.encode()).hexdigest(),
                  method_restored=model.inference_flow==original)
    return wave,record
