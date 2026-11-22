"""Score the frozen X endpoint on C1-171 held-out inputs, separately from the selector."""
import argparse
import csv
import fcntl
import hashlib
import json
from pathlib import Path

from build_scoring_batch_v34 import ASSETS, WHEELS
from guard_c3 import guard
from kaggle_v34 import collect, program, submit
from run_ext_assess_v35 import mixture_runtime_files
from run_sonic_eval_v35 import EVALUATION_SHA, OUT, PIN, inspect_stage, named_shards, stage_spec
from sonic_val_population_v35 import git

WORKER=Path('src/lanes/c3/ext_assess_v35.py')
SCORER_COMMIT='09201895531645ce3c20a337db874935d0aa9517'
METRICS=('pq','mel_ssim','mmsnr')


def pinned_code(path):
    return git('show',SCORER_COMMIT+':'+str(path)).decode()



def specification(stage_path, resume, owner, seconds):
    components=['pq','fidelity']
    name=stage_path.parent.name
    population=stage_spec(named_shards(name))
    producer=json.loads(stage_path.read_bytes())['ref'].split('/')[0]
    stage=inspect_stage(stage_path,producer,name,population)
    native={r['row_id']:r for r in stage['rows']}
    rows={}; reasons=[]; catalog={}
    for item in population['rows']:
        key=item['row_id']; sid=item['source_id']; entry=native[key]
        if entry['status']!='READY':
            reasons.append([key,'shared',entry['reason']])
            continue
        rows[key]=dict(row_id=key,source_id=sid,effect='|'.join(item['types']),types=item['types'],
                       c=entry['c'],x=entry['x'],arms={'X':entry['x']})
        catalog[sid]=dict(credited_artist='')
    if not rows:
        raise ValueError('No native evaluation rows available')
    for ref in resume:
        previous, slug=ref.split('/')
        guard(previous,ref)
        if not slug.startswith('sc203-c3-v34-val-native-'):
            raise ValueError('Unexpected native evaluation score checkpoint')
    files=mixture_runtime_files()
    files['sonic_native_cache_v35.py']=pinned_code(WORKER.parent/'sonic_native_cache_v35.py')
    scorer_sha=hashlib.sha256(json.dumps(['C1-174',[0,1320960],components,files,pinned_code(WORKER)],sort_keys=True).encode()).hexdigest()
    recipe=hashlib.sha256(json.dumps([PIN,EVALUATION_SHA,rows,components,files,pinned_code(WORKER)],
                                     sort_keys=True).encode()).hexdigest()
    scope=dict(release='C1-174',scorer_sha256=scorer_sha,role='held_out_for_design',dataset=population['dataset'],revision=population['revision'],
               roster_sha256=EVALUATION_SHA,stage_ref=stage['ref'],stage_sha256=hashlib.sha256(stage_path.read_bytes()).hexdigest(),
               candidate='X',comparator_alias='BLEND alpha=1',shards=population['shards'],
               clustering='source_id',base_checkpoint_exposure='unknown',selector_inputs_used=0)
    return dict(account=owner,design=PIN,recipe=recipe,kind='mix',stage=stage['ref'],population=scope,
                rows=rows,catalog=catalog,pin={},components=components,files=files,
                resume=resume,missing_at_release=reasons,worker_seconds=seconds-300)


def check_coverage(spec, status, records):
    if (status['release']!='C1-174' or status['numeric_values_released'] is not False
            or status['recipe']!=spec['recipe'] or status['population']!=spec['population']
            or status['scoring_support']!=[0,1320960] or status['metrics']!=list(METRICS)
            or status['n_requested']!=len(spec['rows']) or status['n_sources']!=len(spec['catalog'])):
        raise ValueError('Private X cache has a different scoring identity or population')
    if records is None:
        if status['status']=='COMPLETE':
            raise ValueError('Missing row-level coverage for a completed cache')
        counts=status['n_valid_by_metric']
        if set(counts)!=set(METRICS) or any(not 0<=v<=status['n_requested'] for v in counts.values()):
            raise ValueError('Invalid coverage in partial original snapshot')
        return
    fields={'role','row_id','source_id','arm','support_start','support_stop_exclusive','scorer_sha256','reason'}
    fields.update(f'{asset}_{key}' for asset in ('x','c') for key in ('ref','version','path','sha256'))
    fields.update(metric+'_status' for metric in METRICS)
    if len(records)!=len(spec['rows']) or {r['row_id'] for r in records}!=spec['rows'].keys():
        raise ValueError('Public coverage omits or duplicates a cache key')
    valid=dict.fromkeys(METRICS,0)
    complete=0; sources=set()
    for row in records:
        item=spec['rows'][row['row_id']]
        if (set(row)!=fields or row['role']!='held_out_for_design' or row['arm']!='X'
                or row['source_id']!=item['source_id'] or (row['support_start'],row['support_stop_exclusive'])!=('0','1320960')
                or row['scorer_sha256']!=spec['population']['scorer_sha256']):
            raise ValueError('Unexpected coverage fields, scorer or source')
        for asset in ('x','c'):
            if any(row[asset+'_'+key]!=str(item[asset][key]) for key in ('ref','version','path','sha256')):
                raise ValueError('Cached endpoint refers to another native input')
        statuses=[row[metric+'_status'] for metric in METRICS]
        if not set(statuses)<={'READY','PENDING','ERROR','UNDEFINED'}:
            raise ValueError('Unknown endpoint status')
        full=all(state=='READY' for state in statuses)
        if full==bool(row['reason']):
            raise ValueError('Missingness reason differs from measured coverage')
        if full:
            complete+=1; sources.add(row['source_id'])
        for metric,state in zip(METRICS,statuses):
            valid[metric]+=int(state=='READY')
    if (valid!=status['n_valid_by_metric'] or complete!=status['n_paired_rows']
            or len(sources)!=status['n_sources_with_paired_rows']):
        raise ValueError('Original cache counts do not match row-level coverage')


def record_terminal(owner,name):
    directory=OUT/name
    path=directory/'status.json'
    if not path.is_file():
        return
    status=json.loads(path.read_bytes())
    stage=OUT/status['population']['stage_ref'].split('/')[1]/'manifest.json'
    spec=specification(stage,[],owner,14400)
    coverage_path=directory/'coverage.csv'
    records=None
    if coverage_path.is_file():
        with coverage_path.open(newline='') as stream:
            records=list(csv.DictReader(stream))
    check_coverage(spec,status,records)
    counts=status['n_valid_by_metric']
    fields=','.join(f'{m}={counts[m]}' for m in METRICS)
    print(name,status['status'],status['n_paired_rows'],'/',status['n_requested'],'complete rows',fields)
    ledger=OUT.parent/'RUNS.csv'
    with ledger.open('a+',newline='') as stream:
        fcntl.flock(stream,fcntl.LOCK_EX);stream.seek(0)
        reader=csv.DictReader(stream);ref=owner+'/'+name
        if any(r['kaggle_ref']==ref for r in reader):
            return
        csv.DictWriter(stream,fieldnames=reader.fieldnames).writerow(dict(
            id=name,purpose='C1-174, cache riêng các điểm X của tập đánh giá giữ riêng',
            configuration='CPU v1, PQ(X), Mel-SSIM và Multi-Mel-SNR so với C, prefix 1320960',
            commit='C3 '+SCORER_COMMIT+', C1 '+PIN,dataset='SonicMaster VAL '+','.join(spec['population']['shards']),
            key_result=f"{status['status']} {status['n_paired_rows']}/{status['n_requested']} hàng đủ ba điểm. Độ phủ {fields}.",
            gpu_hours=0,claim_id='C3,H-C1',n_sources=status['n_sources'],kaggle_ref=ref,result_path=str(path)))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('submit','collect'));p.add_argument('owner');p.add_argument('name')
    p.add_argument('--stage',type=Path)
    p.add_argument('--seconds',type=int,default=14400)
    p.add_argument('--resume',action='append',default=[])
    a=p.parse_args();guard(a.owner,a.owner+'/'+a.name)
    if a.action=='collect':
        collect(a.owner,a.name,{'status.json','coverage.csv'},'val_native_scores',OUT/a.name,include_failed=True,
                optional_on_failure={'coverage.csv'})
        record_terminal(a.owner,a.name)
    else:
        if not a.stage or a.seconds<=300: p.error('Supply the collected native stage and sufficient worker time')
        spec=specification(a.stage,a.resume,a.owner,a.seconds)
        submit(a.owner,a.name,program(WORKER,spec,'val_native_scores',worker_source=pinned_code(WORKER)),kernels=[spec['stage'],ASSETS,*a.resume],
               datasets=[WHEELS],timeout=a.seconds)
