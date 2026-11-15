"""Scenario arithmetic from measured timing, executed only on Kaggle."""
import csv,hashlib,json,math,time
from pathlib import Path
from types import SimpleNamespace

def main(spec):
    assert Path('/kaggle/input').exists()
    from runlog import append_run,FIELDS
    tick=time.monotonic();out=Path('scale-forecast');out.mkdir()
    t0=spec['t0_throughput'];assert t0['n_items']==200
    assert abs(t0['wall_s']/200-t0['s_per_item'])<1e-10
    method=spec['method_timing'];assert method['n_sources']==24
    # T0 s/item already counts both GPUs; do not divide by two again.
    rates=dict(exact_session_seconds_per_item=t0['s_per_item'],
        method_and_pinned_metrics_cpu_seconds_per_item=method['wall_s']/method['n_sources'])
    gen=spec['generation_timings'];assert sum(g['samples'] for g in gen)==448 and sum(g['sources'] for g in gen)==64
    rates['legacy_S_V_Cv_generation_session_seconds_per_item']=sum(g['wall_s'] for g in gen)/448
    scenarios=[]
    for name,n in [('replication_198_one_variant',198),('replication_198_all7',198*7),
                   ('full_train_one_variant',23500),('full_train_all7',23500*7),('final_test_all7',1000*7)]:
        infer=n*rates['exact_session_seconds_per_item']/3600
        cpu=n*rates['method_and_pinned_metrics_cpu_seconds_per_item']/3600
        pipeline=n*rates['legacy_S_V_Cv_generation_session_seconds_per_item']/3600
        scenarios.append(dict(name=name,n_items=n,inference_quota_hours_prior=infer,
            inference_quota_hours_20pct_reserve=infer*1.2,gpu_hours_20pct_reserve=infer*1.2*2,
            per_account_quota_hours_equal8=infer*1.2/8,method_score_cpu_wall_hours_prior=cpu,
            alternative_S_V_Cv_pipeline_quota_hours_prior=pipeline,alternative_pipeline_quota_hours_20pct_reserve=pipeline*1.2,
            alternative_pipeline_per_account_equal8=pipeline*1.2/8,
            method_score_cpu_wall_hours_20pct_reserve=cpu*1.2,
            cpu_elapsed_days_assuming8accounts_2sessions_each=cpu*1.2/(8*2*24)))
    result=dict(status='COMPLETE_SCALE_FORECAST',wall_s=time.monotonic()-tick,gpu_h=0,rates=rates,
        timing_method=spec['method'],scenarios=scenarios,official_test_numbers_read=0,
        assumptions=['Timing-only prior, not a throughput guarantee or launch',
            'T0 two-GPU session throughput includes per-item inference but not all staging/startup costs',
            'Pilot wall per item includes setup and metrics; conservative repeated setup approximation',
            'No cost for reusing verified outputs; do not regenerate all TRAIN automatically',
            'S_V_Cv pipeline is an alternative to S-only estimate, not an additive cost; old worker used one device despite allocation',
            'Legacy generation amortizes one Cv per7variants; one-variant scenarios need fresh calibration',
            'Model transfer, ablations, asset staging, storage and network excluded until timing',
            'Equal8 requires input staging/access and quota/slots; currently only2 PhaseA owners staged',
            'CPU scenario assumes2sessions/account for planning, not a documented limit',
            '20pct reserve is a design choice; CPU times are not GPU quota hours'])
    cfg=SimpleNamespace(mode='TIMING_FORECAST',persistent=False,two_gpu=False,vae_fp16=False,amp=False,skip_redundant=True,steps=0,solver='none',guidance=1.,seed=0,vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    append_run(out/'RUN_REGISTRY.csv',spec,cfg,dict(id='scale-up-timing-forecast',official_split='train'),result['wall_s'],dict(operation='timing_only_scenarios',quality_numbers_read=0))
    with (out/'RUN_REGISTRY.csv').open() as f:rows=list(csv.DictReader(f))
    for r in rows:r['gpu_h']='0';r['metrics_ref']=spec['kernel_ref']+'/scale-forecast/result.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
