"""Score the frozen X endpoint on C1-171 held-out inputs, separately from the selector."""
import argparse
import hashlib
import json
from pathlib import Path

from build_scoring_batch_v34 import ASSETS, WHEELS
from guard_c3 import guard
from kaggle_v34 import collect, program, submit
from run_ext_assess_v35 import mixture_runtime_files
from run_sonic_eval_v35 import EVALUATION_SHA, OUT, PIN, inspect_stage, named_shards, stage_spec

WORKER=Path('src/lanes/c3/ext_assess_v35.py')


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
    files['sonic_native_cache_v35.py']=(WORKER.parent/'sonic_native_cache_v35.py').read_text()
    scorer_sha=hashlib.sha256(json.dumps(['C1-174',[0,1320960],components,files,WORKER.read_text()],sort_keys=True).encode()).hexdigest()
    recipe=hashlib.sha256(json.dumps([PIN,EVALUATION_SHA,rows,components,files,WORKER.read_text()],
                                     sort_keys=True).encode()).hexdigest()
    scope=dict(release='C1-174',scorer_sha256=scorer_sha,role='held_out_for_design',dataset=population['dataset'],revision=population['revision'],
               roster_sha256=EVALUATION_SHA,stage_ref=stage['ref'],stage_sha256=hashlib.sha256(stage_path.read_bytes()).hexdigest(),
               candidate='X',comparator_alias='BLEND alpha=1',shards=population['shards'],
               clustering='source_id',base_checkpoint_exposure='unknown',selector_inputs_used=0)
    return dict(account=owner,design=PIN,recipe=recipe,kind='mix',stage=stage['ref'],population=scope,
                rows=rows,catalog=catalog,pin={},components=components,files=files,
                resume=resume,missing_at_release=reasons,worker_seconds=seconds-300)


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
    else:
        if not a.stage or a.seconds<=300: p.error('Supply the collected native stage and sufficient worker time')
        spec=specification(a.stage,a.resume,a.owner,a.seconds)
        submit(a.owner,a.name,program(WORKER,spec,'val_native_scores'),kernels=[spec['stage'],ASSETS,*a.resume],
               datasets=[WHEELS],timeout=a.seconds)
