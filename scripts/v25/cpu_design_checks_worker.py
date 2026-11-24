"""Kaggle-only T8 FAD recipe comparison and Phase A runtime extrapolation."""
import ast
import csv
from dataclasses import dataclass
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import time


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    import numpy as np
    from evaluate import frechet
    from runlog import append_run,FIELDS
    start=time.perf_counter();out=Path('design-checks');out.mkdir()
    @dataclass
    class Config:
        mode:str='DIAGNOSTIC_CPU';persistent:bool=False;two_gpu:bool=False;vae_fp16:bool=False;amp:bool=False
        skip_redundant:bool=True;steps:int=0;solver:str='none';guidance:float=1.;seed:int=20261115
        vae_mode:str='mode';prompt_mode:str='given';input_gain:str='none';clamp:bool=False;stitch:str='official'
    assert sha('paired_metrics.py')==spec['pinned_recipe_sha256']
    source=ast.parse(Path('paired_metrics.py').read_text())
    defs=[n for n in source.body if isinstance(n,ast.FunctionDef) and n.name in ['psd_sqrt','frechet_distance']]
    assert len(defs)==2
    ns={'np':np};exec(compile(ast.Module(body=defs,type_ignores=[]),'pinned_FAD','exec'),ns)
    rng=np.random.default_rng(20261115);fad=[]
    for n,d in [(100,8),(50,512),(64,512),(5,20)]:
        x=rng.standard_normal((n,d));y=rng.standard_normal((n,d))
        for kind,z in [('identity',x.copy()),('shift',x+.1),('scale',x*.7),('independent',y)]:
            begin=time.perf_counter()
            a=float(ns['frechet_distance'](x,z));b=float(frechet(x,z));diff=abs(a-b)
            fad.append(dict(n=n,d=d,case=kind,pinned=a,candidate=b,absdiff=diff,pass_parity=diff<=1e-6+1e-8*abs(a)))
            append_run(out/'RUN_REGISTRY.csv',spec,Config(),dict(id=f'FAD-{n}-{d}-{kind}',official_split='synthetic'),
                time.perf_counter()-begin,dict(operation='FAD_recipe_fixture',n=n,d=d,case=kind,scoring_gpu_h=0))
    (out/'fad_recipe.json').write_text(json.dumps(dict(status='COMPLETE_FAD_RECIPE_FIXTURES',rows=fad,
        pass_parity=all(r['pass_parity'] for r in fad),atol=1e-6,rtol=1e-8,numpy=np.__version__,
        candidate_sha256=sha('evaluate.py'),pinned_sha256=sha('paired_metrics.py')),indent=2)+'\n')
    if spec.get('fad_only'):
        with (out/'RUN_REGISTRY.csv').open() as f:registry=list(csv.DictReader(f))
        for row in registry:row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/design-checks/fad_recipe.json'
        with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(registry)
        result=dict(status='COMPLETE_FAD_RECIPE_RECHECK',fad_pass=all(r['pass_parity'] for r in fad),
            fad_max_absdiff=max(r['absdiff'] for r in fad),wall_s=time.perf_counter()-start,gpu_h=0,
            files={n:sha(out/n) for n in ['fad_recipe.json','RUN_REGISTRY.csv']},a_budget_recomputed=False)
        (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True);return
    roots=[p.parent for p in Path('/kaggle/input').rglob('t0/result.json') if sha(p)==spec['t0_sha256']]
    assert len(roots)==1
    t0=json.loads((roots[0]/'result.json').read_text());pins={r['path']:r['sha256'] for r in t0['outputs']}
    records=[]
    for rank in [0,1]:
        p=roots[0]/f'gpu{rank}.jsonl';assert sha(p)==pins['t0/'+p.name]
        records += [json.loads(line) for line in p.read_text().splitlines()]
    timings={}
    for mode in ['EXACT','APPROX']:
        rows=[r['record'] for r in records if r['type']=='sample' and r['mode']==mode]
        assert len(rows)==200
        timings[mode]={k:float(np.median([r['timings'].get(k,0) for r in rows])) for k in ['vae_encode_s','vae_decode_s','inference_s','stitch_s']}
        timings[mode]['residual_s']=float(np.median([max(0,r['wall_s']-sum(r['timings'].values())) for r in rows]))
    budget=[]
    for row in spec['matrix']['configs']:
        c=row['params'];half=c['precision'] in ['vae_fp16','both'];amp=c['precision'] in ['amp','both']
        vae=timings['APPROX' if half else 'EXACT'];transformer=timings['APPROX' if amp else 'EXACT']
        chunks=2 if c['chunk']=='S_off' else 1
        codec=vae['vae_encode_s']+vae['vae_decode_s']
        flow=transformer['inference_s']*(c['steps']/10)*(4 if c['solver']=='rk4' else 1)*(2 if c['guidance']>1 else 1)
        per_item=chunks*(codec+flow+timings['EXACT']['residual_s'])+(vae['vae_encode_s']/3 if chunks==2 else 0)
        budget.append(dict(config_id=row['id'],family=row['family'],params=c,estimated_single_GPU_s_per_item=per_item,
            estimated_T4_h_64=per_item*64/3600))
    totals={family:sum(r['estimated_T4_h_64'] for r in budget if r['family']==family) for family in ['OFAT','joint']}
    estimate=sum(totals.values())
    cost=dict(status='COMPLETE_A_BUDGET_EXTRAPOLATION_NOT_RUNTIME_MEASUREMENT',n_configs=len(budget),n_items=64,
        inference_count=len(budget)*64,timings_measured_T0=timings,rows=budget,estimated_T4_h_by_family=totals,
        estimated_T4_h=estimate,estimated_with_30percent_reserve_T4_h=estimate*1.3,cap_T4_h=4,
        fits_estimated_cap=estimate*1.3<=4,
        assumptions=['T0 component medians transfer to A','Partial precision costs compose from EXACT/APPROX components',
            'rk4 is4 model evaluations per step','CFG>1 doubles transformer cost','Two chunks approximately double codec/flow with extra10s carry encode',
            'No inference caching or batching beyond verified T0 engine','30percent reserve is a planning allowance, not a proven upper bound'],
        excludes=['CPU metric/importance time','additional Cv/V and HTDemucs GPU work','exact reruns for selected precision screening contrasts'],
        matrix_sha256=spec['matrix_sha256'],t0_result_sha256=spec['t0_sha256'],science_runs_A=0)
    (out/'a_budget.json').write_text(json.dumps(cost,indent=2)+'\n')
    with (out/'RUN_REGISTRY.csv').open() as f:registry=list(csv.DictReader(f))
    for row in registry:row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/design-checks/fad_recipe.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(registry)
    result=dict(status='COMPLETE_CPU_DESIGN_CHECKS',fad_pass=all(r['pass_parity'] for r in fad),
        fad_max_absdiff=max(r['absdiff'] for r in fad),a_estimated_T4_h=estimate,a_with_reserve_T4_h=estimate*1.3,
        files={n:sha(out/n) for n in ['fad_recipe.json','a_budget.json','RUN_REGISTRY.csv']},wall_s=time.perf_counter()-start,gpu_h=0)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
