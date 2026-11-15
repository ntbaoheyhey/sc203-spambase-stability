"""Timing-only Phase A planning. Run only on Kaggle, before quality inspection."""
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import time


def rank(value):return hashlib.sha256(('20261115:A-cost:'+value).encode()).hexdigest()


def balanced_subset(rows,n):
    assert len(rows)==64 and len({r['source_id'] for r in rows})==64
    assert n%2==0 and 10<=n<=64
    if n==64:return [r['id'] for r in rows]
    cells=defaultdict(list)
    for row in rows:cells[(row['group'],row['vocal_class'])].append(row)
    groups=sorted({r['group'] for r in rows},key=rank);assert len(groups)==5
    for cell in cells:cells[cell].sort(key=lambda r:rank(r['source_id']))
    count=Counter();chosen=[]
    for _ in range(n//2):
        available=[g for g in groups if all(count[g]<len(cells[(g,c)]) for c in ['vocal','no_vocal'])]
        if not available:return None
        group=min(available,key=lambda g:(count[g],rank(g)))
        chosen.extend(cells[(group,c)][count[group]]['id'] for c in ['vocal','no_vocal']);count[group]+=1
    if max(count[g] for g in groups)-min(count[g] for g in groups)>1:return None
    return chosen


def project(matrix,rows,pilot,pilot_charge,available):
    assert len(matrix['configs'])==62 and len({c['id'] for c in matrix['configs']})==62
    assert set(available)=={'aajayagh','lquangnhtt'} and all(v>0 for v in available.values())
    assert 0<=pilot_charge<32
    timings=defaultdict(list);timing_ids=defaultdict(set);reuse=defaultdict(dict)
    for item in pilot['rows']:
        p=item['params'];key=(p['steps'],p['solver'],p['guidance'])
        duration=float(item['record']['wall_s'])+float(item['export_s'])
        assert math.isfinite(duration) and duration>0
        timings[key].append(duration)
        timing_ids[key].add(item['item_id'])
        reuse[json.dumps(p,sort_keys=True)][item['item_id']]=dict(file=item['file'],sha256=item['sha256'])
    assert len(timings)==29 and all(len(v)==4 for v in timings.values()) and len(pilot['rows'])==116
    assert all(len(ids)==4 for ids in timing_ids.values())
    expected={(c['params']['steps'],c['params']['solver'],c['params']['guidance']) for c in matrix['configs']}
    assert set(timings)==expected
    audits=[]
    for reduced_n in [64,*range(62,9,-2)]:
        subset=balanced_subset(rows,reduced_n)
        if subset is None:continue
        work=[];config_plans=[]
        for config in matrix['configs']:
            p=config['params'];eligible=p['steps']==100 or p['solver']=='rk4'
            ids=subset if eligible else [r['id'] for r in rows]
            prior=reuse[json.dumps(p,sort_keys=True)]
            reused={item:prior[item] for item in ids if item in prior};remaining=[item for item in ids if item not in reused]
            # No optimistic precision speed-up is assumed from the FP32 pilot.
            per_item=(max(timings[(p['steps'],p['solver'],p['guidance'])])*1.25+2)*(2 if p['chunk']=='S_off' else 1)
            max_items=2*int((7200-180)//per_item)
            if max_items<2:raise ValueError('One pair cannot fit a bounded job')
            config_plans.append(dict(config,selected_item_ids=ids,n_selected=len(ids),reused=reused,
                remaining_item_ids=remaining,projected_item_s=per_item,reduction_eligible=eligible))
            for i in range(0,len(remaining),max_items):
                chunk=remaining[i:i+max_items]
                work.append(dict(config_id=config['id'],item_ids=chunk,
                    duration_s=math.ceil(len(chunk)/2)*per_item))
        # First-fit decreasing packing; one config may be split without losing items.
        jobs=[]
        for piece in sorted(work,key=lambda r:(-r['duration_s'],r['config_id'])):
            slot=next((j for j in jobs if j['predicted_s']+piece['duration_s']<=7200),None)
            if slot is None:slot=dict(kind='sweep',pieces=[],predicted_s=180.);jobs.append(slot)
            slot['pieces'].append(piece);slot['predicted_s']+=piece['duration_s']
        for job in jobs:job['timeout_s']=60*math.ceil(job['predicted_s']/60)
        # H-A2 needs V/Cv on these same 64 TRAIN sources; reserve its whole cap.
        jobs.append(dict(kind='codec_controls',pieces=[],predicted_s=1800.,timeout_s=1800,
                         item_ids=[r['id'] for r in rows],n_vae_outputs=128))
        quota_hours=sum(j['timeout_s'] for j in jobs)/3600
        loads={owner:0. for owner in available};feasible=True
        for job in sorted(jobs,key=lambda j:-j['timeout_s']):
            duration=job['timeout_s']/3600
            owners=[owner for owner in loads if loads[owner]+duration<=available[owner]]
            if not owners:feasible=False;break
            owner=min(owners,key=lambda o:((loads[o]+duration)/available[o],o))
            job['account']=owner;loads[owner]+=duration
        audits.append(dict(expensive_n=reduced_n,total_cap_hours_including_pilot=pilot_charge+quota_hours,
                           owner_assignment_feasible=feasible))
        if pilot_charge+quota_hours>32 or not feasible:continue
        definitions={c['id']:c for c in matrix['configs']}
        for index,job in enumerate(jobs):
            job['index']=index
            merged=defaultdict(list)
            for piece in job.pop('pieces'):merged[piece['config_id']].extend(piece['item_ids'])
            job['configs']=[dict(definitions[key],item_ids=ids) for key,ids in sorted(merged.items())]
        for plan in config_plans:
            scheduled=[i for j in jobs for c in j['configs'] if c['id']==plan['id'] for i in c['item_ids']]
            assert len(scheduled)==len(set(scheduled)) and set(scheduled)==set(plan['remaining_item_ids'])
            assert set(scheduled)|set(plan['reused'])==set(plan['selected_item_ids'])
        return dict(status='COMPLETE_A_TIMING_PROJECTION',n_configs=62,configs=config_plans,jobs=jobs,
            expensive_n=reduced_n,full_n=64,pilot_charge_quota_hours=pilot_charge,
            projected_sweep_quota_hours=quota_hours,total_cap_quota_hours=pilot_charge+quota_hours,
            supplementary_gpu_hours=2*(pilot_charge+quota_hours),per_account_cap_hours=loads,
            selection_audit=audits,quality_numbers_read=0,codec_control_cap_quota_hours=.5,
            charge_note='Pilot account delta is a conservative bound when other work overlaps',
            assumptions=['max of four FP32 pilot timings','25% margin plus 2 seconds per item',
                         'S_off two-chunk factor','180-second job startup allowance',
                         '0.5 quota-hour reserved for 128 same-cohort V/Cv FP32 controls',
                         'caps rounded upward to minutes; quota remains monitored at submission'])
    raise ValueError('No permitted balanced subset fits the 32-quota-hour budget and owner quotas')


def main(spec):
    assert Path('/kaggle/input').exists(),'Kaggle-only computation'
    started=time.perf_counter();out=Path('a-projection');out.mkdir()
    from dataclasses import dataclass
    from runlog import append_run
    charge=max(spec['pilot_wall_s']/3600,spec['pilot_account_quota_delta'])
    assert spec['pilot_account_quota_delta']>=0,'Quota reset requires an explicit accounting reconciliation'
    result=project(spec['matrix'],spec['cohort_rows'],spec['pilot_timing_rows'],charge,spec['available_quota'])
    result.update(wall_s=time.perf_counter()-started,gpu_h=0,
                  pilot_result_sha256=spec['pilot_result_sha256'],matrix_sha256=spec['matrix_sha256'],
                  cohort_sha256=spec['cohort_sha256'],quota_snapshots=spec['quota_snapshots'],training_steps=0)
    @dataclass
    class Config:
        mode:str='A_TIMING_PROJECTION';persistent:bool=False;two_gpu:bool=False;vae_fp16:bool=False;amp:bool=False
        skip_redundant:bool=True;steps:int=0;solver:str='none';guidance:float=1.;seed:int=20261115
        vae_mode:str='none';prompt_mode:str='none';input_gain:str='none';clamp:bool=False;stitch:str='none'
    append_run(out/'RUN_REGISTRY.csv',spec,Config(),dict(id='a-cost-projection',source_id='train64',official_split='train'),
        result['wall_s'],dict(operation='timing_only_budget_projection',quality_numbers_read=0,scoring_gpu_h=0))
    result['registry_sha256']=hashlib.sha256((out/'RUN_REGISTRY.csv').read_bytes()).hexdigest()
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:result[k] for k in ['status','n_configs','expensive_n','total_cap_quota_hours','per_account_cap_hours','quality_numbers_read']}),flush=True)
