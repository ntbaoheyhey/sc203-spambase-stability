"""OFAT contrasts, source-paired seed floors and explicit hypothesis gaps."""
import csv,hashlib,json,time
from pathlib import Path
from types import SimpleNamespace


def main(spec):
    assert Path('/kaggle/input').exists(), 'Kaggle-only statistical execution'
    from threadpoolctl import threadpool_limits
    from a_chunk_analysis_worker import load_complete
    from a_chunk_stats import summarize
    from a_ofat_stats import noise_floors,assess_effect,h7_analysis,precision_components
    from runlog import append_run,FIELDS
    start=time.monotonic();out=Path('a-ofat');out.mkdir()
    complete,incomplete=load_complete(spec)
    configs={c['id']:c for c in spec['matrix']['configs'] if c['family']=='OFAT'}
    assert 'O00' in complete,'OFAT requires complete64-source reference'
    summaries={}
    cfg=SimpleNamespace(mode='A_OFAT_ANALYSIS',persistent=False,two_gpu=False,vae_fp16=False,amp=False,
        skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261118,vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    with threadpool_limits(limits=2):
        for cid in sorted(set(configs)&set(complete)):
            began=time.monotonic();summary=summarize(complete[cid],complete['O00'])
            summary['config']=configs[cid];summaries[cid]=summary
            append_run(out/'RUN_REGISTRY.csv',spec,cfg,dict(id=cid,official_split='train'),
                time.monotonic()-began,dict(operation='A_OFAT_paired_source',n_sources=64,selection=False))
            print('A_OFAT_SUMMARY',cid,flush=True)
        floors=noise_floors(complete,summaries,spec['matrix'],spec['cohort']['source_ids'])
        for cid,summary in summaries.items():
            summary['seed_interpretation']={m:assess_effect(v,floors['outcomes'].get(m,{}).get('floor95'))
                for m,v in summary['contrasts']['S_O00'].items()} if cid!='O00' else {}
            (out/(cid+'.json')).write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
        hypotheses={h:dict(verdict='INCONCLUSIVE',reason='Required adopted ear measurements not available')
            for h in ['H-A1','H-A2','H-A3','H-A4','H-A6']}
        hypotheses['H-A5']=precision_components(summaries,floors,spec['matrix'])
        hypotheses['H-A7']=h7_analysis(complete,spec['matrix'],spec['cohort'])
    (out/'seed_floors.json').write_text(json.dumps(floors,indent=2,allow_nan=False)+'\n')
    (out/'hypotheses.json').write_text(json.dumps(hypotheses,indent=2,allow_nan=False)+'\n')
    with (out/'RUN_REGISTRY.csv').open() as f:rows=list(csv.DictReader(f))
    for row in rows:row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/a-ofat/'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS);writer.writeheader();writer.writerows(rows)
    result=dict(status='COMPLETE_A_OFAT_ANALYSIS',complete_configs=sorted(summaries),
        missing_ofat_configs=sorted(set(configs)-set(summaries)),incomplete_configs=incomplete,
        n_sources=64,seed_floor_status=floors['status'],wall_s=time.monotonic()-start,gpu_h=0,
        cohort_sha256=spec['cohort_sha256'],matrix_sha256=spec['matrix_sha256'],metric_binding=spec['binding'],
        official_split='train',fresh_test_accessed=False,audio_calls=0,selection=False,
        limitation='Hypothesis components requiring adopted ears remain pending; no joint importance here',
        evidence={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir() if p.is_file()})
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
