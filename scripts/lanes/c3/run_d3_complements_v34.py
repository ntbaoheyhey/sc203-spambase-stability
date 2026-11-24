"""Score the whole-mix components for the D3 pilot or C4's final panel."""
import argparse
import hashlib
import json
import subprocess
from collections import Counter
from pathlib import Path

from build_scoring_batch_v34 import ASSETS, WHEELS
from d3_panel_v35 import final_panel, original_s_pq
from devfit32_inputs_v34 import FAST, OUT, cohort, scalars
from kaggle_v34 import collect, program, submit


def prepare(owner, panel15=False):
    lock, cohort_rows=cohort()
    if panel15:
        request, roster, _ = final_panel(lock)
    else:
        request=json.loads((OUT/'requests/d3_paired_full_vocal_plan_v33.json').read_text())
        assert request['support']['scoring_support']==[0,1320960]
    assert request['split']=='DEV_FIT' and request['split_lock_sha256']==lock and not request['gate_eligible']
    arms=request['candidate_arms']
    assert arms==['S','SEP_SM','SEP_SM_V']
    items={r['row_id']:r for r in request['items']}
    members={key:cohort_rows[key] for key in items}
    if not panel15:
        assert len(items)==len(request['items'])==14
        assert Counter(r['source_id'] for r in members.values())=={'1492585':7,'1683638':7}
    assert all(r['source_id']==members[k]['source_id'] for k,r in items.items())
    components=['pq'] if panel15 else ['pq','clap','visqol']
    rows={}
    for key,r in items.items():
        pins=r['arms']
        rows[key]=dict(clean=pins['C'],x=pins['X'],arms={
            a:dict(path=pins[a]['path'],sha256=pins[a]['sha256'],components=[] if a=='S' else components)
            for a in arms})
    previous={k:{a:{} for a in arms} for k in items}
    jobs=[] if panel15 else ['d3-p001-fast-r1','d3-p002-fast-r1','reference28-full-r3']
    for job in jobs:
        path=OUT/'jobs'/('c3-v33-'+job)/'collected/c3-v33-devfit-scores/result.json'
        original=json.loads(path.read_text())
        assert original['status']=='COMPLETE' and original['split_lock_sha256']==lock
        for r in original['rows']:
            k,a=r['row_id'],r['arm']
            if k not in items or (job=='reference28-full-r3' and a!='S'):
                continue
            assert members[k]['source_id']==r['source_id'] and r['score_support']==[0,1320960]
            assert r['alignment']=='raw' and not r['gain_fit']
            for role in ('C','X',a):
                assert r['audio_pins'][role]['sha256']==items[k]['arms'][role]['sha256']
            selected=('pq','visqol') if job=='reference28-full-r3' else FAST
            for metric,val in scalars(r):
                if metric in selected:
                    assert val is not None and metric not in previous[k][a]
                    previous[k][a][metric]=val
            if job=='reference28-full-r3':
                assert len(r['clap_embedding'])==512 and r['clap_recipe'].startswith('C1_music_audioset_epoch15;')
    if panel15:
        for k, value in original_s_pq(items, lock).items():
            previous[k]['S']['pq'] = value
    else:
        assert all(set(previous[k][a])==set(FAST)|({'pq','visqol'} if a=='S' else set()) for k in items for a in arms)
    main_pin=request['requested_harness_commit']
    pinned=json.loads((OUT/'jobs/c3-v33-d3-p001-fast-r1/manifest.json').read_text())['source_hashes']
    files={}
    for name in pinned:
        if name.startswith('src/lanes/c3/'):
            raw=subprocess.check_output(['git','show',main_pin+':'+name])
            assert hashlib.sha256(raw).hexdigest()==pinned[name]
            files[name]=raw.decode()
    analysis=Path('src/lanes/c3/d3_mix_summary_v34.py')
    files[str(analysis)]=analysis.read_text()
    spec=dict(account=owner,panel='D3_DEV_FIT2',split_lock=lock,membership=members,rows=rows,
              previous=previous,components=components,files=files,worker_seconds=6900)
    if panel15:
        spec.update(panel='D3_DEV_FIT', d3_roster=roster, mix_metrics=['pq'])
    spec['plan_id']=hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest()
    kernels = set(request['kernel_sources'])
    if panel15:
        kernels.add(ASSETS)
    return spec,sorted(kernels),sorted({WHEELS,*request['dataset_sources']})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('submit','collect'))
    parser.add_argument('owner')
    parser.add_argument('name')
    parser.add_argument('--resume')
    parser.add_argument('--panel15', action='store_true', help='Use the frozen v35 roster and whole-mix PQ')
    args=parser.parse_args()
    if args.action=='collect':
        collect(args.owner,args.name,{'result.json','d3_mix_paired.csv','d3_mix_sources.csv'},
                'batch_v34',OUT/'devfit32_v34'/args.name,include_failed=True)
    else:
        spec,kernels,datasets=prepare(args.owner, args.panel15)
        if args.resume:
            if not args.resume.startswith(args.owner+'/sc203-c3-v34-d3-'):
                parser.error('Expected an earlier D3 component run on this account')
            spec['resume']=args.resume
            kernels=[*kernels,args.resume]
        submit(args.owner,args.name,program(Path('src/lanes/c3/devfit32_batch_v34.py'),spec,'batch_v34'),
               kernels,datasets,timeout=7200)
