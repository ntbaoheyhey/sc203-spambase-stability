"""Freeze v8 source selection and a conservative pre-result cost model."""
import math
from collections import Counter, defaultdict
from pathlib import Path
from sonic_refine.common import read_json, read_jsonl, write_json, write_jsonl, sha, digest, now

OUT=Path('outputs/v8_20261107T051659Z')
OLD=Path('outputs/v5_panel_20261106T025157Z')

def select(rows,n):
    attrs=sorted({a for r in rows for a in r['specifics']})
    counts=Counter(); used=set(); selected=[]
    order=sorted(rows,key=lambda r:digest([8203,'R2',r['id']]))
    for a in sorted(attrs,key=lambda a:len({r['source_id'] for r in rows if a in r['specifics']})):
        while counts[a]<8:
            r=next(r for r in order if r['source_id'] not in used and a in r['specifics'])
            used.add(r['source_id']);selected.append(r); counts.update(r['specifics'])
    if len(selected)>n: raise ValueError('Budget cannot cover eight sources per attribute')
    for r in order:
        if len(selected)==n: break
        if r['source_id'] not in used:
            used.add(r['source_id']); selected.append(r); counts.update(r['specifics'])
    assert len(selected)==n and min(counts.values())>=8
    return sorted(selected,key=lambda r:digest([8203,'execution',r['id']])),dict(counts)

def main():
    assert not Path('STOP').exists()
    if (OUT/'selection.json').exists(): raise ValueError('Selection already sealed')
    b1=OLD/'b1/download/outputs'/OLD.name/'b1/panel'
    summary=read_json(b1/'summary.json'); session=read_json(b1/'session.json')
    # B1's 13.618 s/clip includes inference, paired metrics and pinned PQ/CLAP.
    # 20 s/clip includes 6.382 s extra for original CLAP and attribute metrics.
    # Two sessions each reserve 300 s setup; budget includes 25% margin.
    per=20; setup=300; sessions=2; margin=1.25; gpus=2
    n=math.floor((7*3600/(margin*gpus)-sessions*setup)/per)
    full=margin*gpus*(math.ceil(7000*per/6600)*setup+7000*per)/3600
    rows=read_json(OUT/'official-test-catalog.json')
    chosen,counts=select(rows,n)
    for r in chosen: r['split']='reproduction_test'
    write_jsonl(OUT/'r2-manifest.jsonl',chosen)
    write_json(OUT/'selection.json',{'utc':now(),'rule':'A','label':'partial_reproduction',
       'seed':8203,'population_rows':len(rows),'population_sources':len({r['source_id'] for r in rows}),
       'selected_rows':n,'selected_sources':len({r['source_id'] for r in chosen}),
       'attribute_source_counts':counts,'degradation_counts':dict(Counter(len(r['specifics']) for r in chosen)),
       'method':'minimum eight distinct sources per attribute in rarity order; hash-random fill, at most one row per source',
       'catalog_sha256':sha(OUT/'official-test-catalog.json'),'manifest_sha256':sha(OUT/'r2-manifest.jsonl'),
       'selection_uses_new_scores':False,
       'note':'No historical-score filter; reproduction evaluates fixed upstream, never selects a configuration on this test cohort.'})
    write_json(OUT/'r2-projection.json',{'utc':now(),'rule':'A,H1','maximum_r2_t4_hours':7,
       'margin':margin,'allocated_gpu_count':gpus,'per_clip_wall_seconds':per,'setup_per_session_seconds':setup,
       'planned_sessions':sessions,'n':n,'projected_t4_hours':margin*gpus*(sessions*setup+n*per)/3600,
       'next_larger_n_t4_hours':margin*gpus*(sessions*setup+(n+1)*per)/3600,
       'full_official_test_projected_t4_hours':full,
       'timing_evidence':str(b1/'summary.json'),'timing_sha256':sha(b1/'summary.json'),
       'b1_total_worker_wall_seconds':summary['wall_seconds'],'b1_worker_seconds_per_clip':summary['wall_seconds']/64,
       'b1_setup_seconds':session['wall_seconds']-summary['wall_seconds'],
       'assumptions':['Same sequential cuda:0 path, conservatively charge both allocated T4s',
           'Added original CLAP and attribute metrics fit 6.382 seconds/clip headroom; reproject after first shard',
           'Model downloads and CPU verification excluded from GPU time but all allocated session wall time charged',
           'No outcome-dependent increase in sample size; timeout resumes only completed receipts']})
    print({'n':n,'counts':counts,'hours':margin*gpus*(sessions*setup+n*per)/3600,'full_hours':full})
if __name__=='__main__': main()
