"""Check source reuse in fixed VAL roles from original C on private Kaggle."""
import argparse
import json
from pathlib import Path

from guard_c3 import guard
from kaggle_v34 import collect, program, submit
from run_sonic_eval_v35 import OUT as EVAL_OUT, SHARDS, inspect_stage, stage_spec
from run_sonic_selector_v35 import OUT as SELECT_OUT, REV, ROSTER_SHA, read_result

WORKER = Path('src/lanes/c3/sonic_val_clean_overlap_v35.py')


def inputs():
    rows=[]
    published=[(SELECT_OUT/'sc203-c3-v34-val-selector-stage24-r1',ROSTER_SHA,'selector_stage','separator_selection',24,168)]
    for group in (SHARDS[:1],SHARDS[1:4],SHARDS[4:8],SHARDS[8:]):
        spec=stage_spec(group)
        suffix=group[0] if len(group)==1 else group[0]+'-'+group[-1]
        paths=sorted(EVAL_OUT.glob(f'sc203-c3-v34-val-eval-stage-{suffix}-r*/manifest.json'),
                     key=lambda p:int(p.parent.name.rsplit('-r',1)[1]))
        completed=[]
        identities=None
        for path in paths:
            owner=json.loads(path.read_bytes())['ref'].split('/')[0]
            m=inspect_stage(path,owner,path.parent.name,spec)
            if m['status']=='FINAL' and m['n_ready']==len(spec['rows']):
                hashes={r['row_id']:(r['c']['sha256'],r['x']['sha256']) for r in m['rows']}
                if identities is not None and identities!=hashes:
                    raise ValueError('Conflicting final native releases for '+suffix)
                identities=hashes;completed.append(path.parent)
        if not completed:
            raise ValueError('Awaiting final native evaluation release '+suffix)
        published.append((completed[0],spec['roster_sha256'],'val_eval_stage',
                          'held_out_for_design',len(spec['source_ids']),len(spec['rows'])))
    seen=set()
    for folder,roster_sha,layout,role,n_tracks,n_rows in published:
        d,sha=read_result(folder/'manifest.json',roster_sha,folder.name,role)
        keys={r['row_id'] for r in d['rows'] if r['status']=='READY'}
        if (d['status']!='FINAL' or d['n_sources_ready']!=n_tracks or d['n_ready']!=n_rows
                or len(keys)!=n_rows or keys & seen):
            raise ValueError('Incomplete or overlapping native release')
        seen.update(keys)
        rows.append(dict(ref=d['ref'],layout=layout,role=role,sha256=sha,roster_sha256=roster_sha))
    return rows


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('submit','collect'));p.add_argument('owner');p.add_argument('name')
    a=p.parse_args();guard(a.owner,a.owner+'/'+a.name)
    if a.action=='collect':
        collect(a.owner,a.name,{'source_hashes.csv','duplicate_sources.csv','result.json'},'clean_overlap',EVAL_OUT/a.name)
    else:
        sources=inputs()
        submit(a.owner,a.name,program(WORKER,dict(inputs=sources,revision=REV),'clean_overlap'),kernels=[s['ref'] for s in sources],timeout=2700)
