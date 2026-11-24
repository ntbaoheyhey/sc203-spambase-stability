"""Allocate fresh cohorts from frozen Kaggle domain labels, never quality scores."""
import argparse,csv,hashlib,json,re
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
import sys
sys.path.insert(0,'scripts/v25')
from prepare_ear_pair import verified

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rank(s):return hashlib.sha256(('20261117:'+s).encode()).hexdigest()

def source_ids(value):
    result=set()
    if isinstance(value,dict):
        for k,v in value.items():
            if k in ['source_id','original_id'] and isinstance(v,(str,int)):result.add(str(v))
            elif k in ['source_ids','excluded_source_ids','eligible_sources','calibration_sources','protected_reserve_sources'] and isinstance(v,list):result.update(str(x) for x in v if isinstance(x,(str,int)))
            elif k in ['id','item_id'] and isinstance(v,str) and re.fullmatch(r'\d+_deg\d+',v):result.add(v.split('_deg')[0])
            else:result.update(source_ids(v))
    elif isinstance(value,list):
        for v in value:result.update(source_ids(v))
    return result

def assign(ids,options,quotas):
    # Metadata matching only. Preserve the original first-feasible row ordering,
    # but prove suffix feasibility by augmenting paths instead of exponential DFS.
    from functools import lru_cache
    groups=tuple(quotas)
    allowed=[{r['stratum'] for r in options[s]} for s in ids]
    @lru_cache(maxsize=None)
    def feasible(start,counts):
        slots=[g for g,n in zip(groups,counts) for _ in range(n)]
        if len(slots)!=len(ids)-start:return False
        owners={}
        def augment(i,seen):
            for slot,g in enumerate(slots):
                if slot in seen or g not in allowed[i]:continue
                seen.add(slot)
                if slot not in owners or augment(owners[slot],seen):
                    owners[slot]=i
                    return True
            return False
        return all(augment(i,set()) for i in range(start,len(ids)))
    remaining=dict(quotas);result=[]
    assert feasible(0,tuple(remaining[g] for g in groups)),'Metadata cannot meet preregistered quotas'
    for i,sid in enumerate(ids):
        candidates=sorted(options[sid],key=lambda r:(-remaining[r['stratum']],rank(r['id'])))
        for row in candidates:
            g=row['stratum']
            if remaining[g]==0:continue
            rest=dict(remaining);rest[g]-=1
            if feasible(i+1,tuple(rest[k] for k in groups)):
                result.append(row);remaining=rest
                break
        else:raise AssertionError('Feasible metadata assignment lost')
    assert not any(remaining.values()) and len(result)==len(ids)
    return result

def select_feasible(available,labels,options,per_domain,quotas):
    """Lexicographically earliest hash-ranked metadata-feasible source subset."""
    ranked=sorted(available,key=rank)
    domains={d:per_domain for d in ['vocal','no_vocal']}
    def can_fill(remaining,chosen):
        # Integral max-flow checks domain quotas and one stratum per source.
        graph={}
        def edge(a,b,c):
            graph.setdefault(a,{})[b]=c;graph.setdefault(b,{})[a]=0
        def path(a,seen):
            if a=='sink':return []
            seen.add(a)
            for b,c in graph[a].items():
                if c>0 and b not in seen:
                    tail=path(b,seen)
                    if tail is not None:return [(a,b)]+tail
            return None
        counts=Counter(labels[s]['vocal_class'] for s in chosen)
        if any(counts[d]>domains[d] for d in domains):return False
        # Force chosen sources by giving each one its own source-edge unit.
        for d,n in domains.items():edge('root','domain:'+d,n-counts[d])
        for sid in chosen:
            edge('root','id:'+sid,1)
        for sid in remaining:
            edge('domain:'+labels[sid]['vocal_class'],'id:'+sid,1)
        for sid in list(chosen)+list(remaining):
            for g in sorted({r['stratum'] for r in options[sid]}):edge('id:'+sid,'group:'+g,1)
        for g,n in quotas.items():edge('group:'+g,'sink',n)
        total=sum(quotas.values());flow=0
        while flow<total:
            route=path('root',set())
            if route is None:return False
            for a,b in route:graph[a][b]-=1;graph[b][a]+=1
            flow+=1
        return True
    assert can_fill(ranked,[]),'Entire remaining frame cannot meet domain/stratum quotas'
    selected=[]
    for i,sid in enumerate(ranked):
        if len(selected)==sum(quotas.values()):break
        if can_fill(ranked[i+1:],selected+[sid]):selected.append(sid)
    assert len(selected)==sum(quotas.values()) and Counter(labels[s]['vocal_class'] for s in selected)==domains
    return selected

def main():
    parser=argparse.ArgumentParser()
    choice=parser.add_mutually_exclusive_group()
    choice.add_argument('--next-pair',action='store_true',help='Allocate K2 then K3 without touching locked K1+/K6')
    choice.add_argument('--k5',action='store_true',help='Allocate K5 from batch2 only; preserve all four prior cohorts')
    choice.add_argument('--k7',action='store_true',help='Allocate K7 after K5 and verified K1+ pilot/long diagnostics')
    args=parser.parse_args()
    batch2=args.k5 or args.k7
    names=['k7'] if args.k7 else (['k5'] if args.k5 else (['k2','k3'] if args.next_pair else ['k1plus','k6']))
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    targets={name:Path('outputs/v26/cohorts')/(name+'_train64.json') for name in names}
    if args.next_pair or batch2:
        prior_names=['k1plus','k6','k2','k3'] if batch2 else ['k1plus','k6']
        if args.k7:prior_names.append('k5')
        assert all((Path('outputs/v26/cohorts')/(name+'_train64.json')).exists() for name in prior_names)
        assert all((Path('docs/v26/prereg')/(name.upper()+'.md')).exists() for name in names)
    assert not any(p.exists() for p in targets.values()),'Never overwrite a locked cohort'
    cp=Path('outputs/v26/cohorts')/('train_pool_extension_b2.json' if batch2 else 'train_pool_extension.json')
    frame=json.loads(cp.read_text());jobtag='-b2' if batch2 else ''
    excluded=set(frame['excluded_source_ids']);inputs=[dict(ref=str(cp),sha256=sha(cp))]
    if args.k7:
        sys.path.insert(0, 'scripts/v28')
        from k7_prerequisites import scale_prerequisite
        scale_inputs, _ = scale_prerequisite()
        inputs.extend(dict(ref=str(p), sha256=sha(p)) for p in scale_inputs)
        k1cp=Path('outputs/v26/cohorts/k1plus_train64.json')
        for job,relative,status in [
            ('v26-k1plus-aggregate-pilot-r1','pilot-aggregate/result.json','COMPLETE_FRESH_PILOT_AGGREGATE'),
            ('v26-k1plus-score-long-proxy-r1','long-score/result.json','COMPLETE_K1PLUS_LONG_PROXY_DIAGNOSTICS')]:
            p,m,r=verified(job,relative)
            assert r['status']==status and r['n_sources']==16 and r['cohort_sha256']==sha(k1cp)
            inputs.append(dict(ref=str(p),sha256=sha(p)))
    clean={};labels={};allowed_label_jobs={}
    for i in range(4):
        sp,sm,sr=verified(f'v26-train-c{jobtag}-p{i}-r1','train-stage/result.json')
        lp,lm,lr=verified(f'v26-t6-extension{jobtag}-p{i}-r1','v25-vocals/result.json')
        assert sm['account']==lm['account']==('lquangnhtt' if batch2 else 'aajayagh')
        per=lp.with_name('per_source.jsonl');assert any(o['path']==str(per) and o['sha256']==sha(per) for o in lm['outputs'])
        assert sr['pool_sha256']==sha(cp) and sr['dataset_revision']==frame['dataset_revision']
        assert lr['status']=='COMPLETE_VOCAL_LABELS' and lr['n_sources']==sr['n_eligible']
        eligible={r['source_id']:r for r in sr['rows'] if r['eligible_for_cohort']}
        current={r['source_id']:r for r in map(json.loads,per.read_text().splitlines())}
        assert set(current)==set(eligible) and not set(current).intersection(labels)
        for sid,label in current.items():
            assert label['split']=='train' and label['clean_sha256']==eligible[sid]['C_sha256']
            assert label['vocal_class'] in ['vocal','no_vocal','ambiguous']
            row=eligible[sid];clean[sid]=dict(C_file=row['C_file'],C_sha256=row['C_sha256'],clean_stage_ref=sm['kernel_ref'],clean_stage_sha256=sha(sp),label_ref=lm['kernel_ref'],label_result_sha256=sha(lp))
        labels.update(current);allowed_label_jobs[lm['kernel_ref'].split('/sc203-')[1]]=current
        inputs.extend(dict(ref=str(p),sha256=sha(p)) for p in [sp,lp,per])
    assert set(labels).issubset(frame['source_ids'])
    # Snapshot already excludes every prior cohort/registry identity. Refresh changes
    # after recruitment; only exact verified extension stem-analysis rows are exempt.
    before={r['path']:r['sha256'] for r in frame['input_pins']}
    for p in sorted(Path('outputs').glob('v2*/cohorts/*.json')):
        if p==cp:continue
        h=sha(p)
        if before.get(str(p))!=h:excluded.update(source_ids(json.loads(p.read_text())))
        inputs.append(dict(ref=str(p),sha256=h))
    registries=[Path('outputs/v25/RUN_REGISTRY.csv'),*sorted(Path('outputs/v25/RUN_REGISTRY.parts').glob('*.csv')),*sorted(Path('registry').glob('*.jsonl'))]
    for p in registries:
        h=sha(p);inputs.append(dict(ref=str(p),sha256=h))
        if before.get(str(p))==h:continue
        with p.open() as f:
            rows=csv.DictReader(f) if p.suffix=='.csv' else (json.loads(l) for l in f if l.strip())
            for row in rows:
                params=json.loads(row['other_params_json']) if row.get('other_params_json') else {}
                sid=str(params.get('source_id',''));job=row.get('job')
                if job in allowed_label_jobs:
                    assert params.get('operation')=='stem_analysis' and sid in allowed_label_jobs[job]
                    assert params['waveform_sha256']==allowed_label_jobs[job][sid]['clean_sha256']
                    continue
                excluded.update(source_ids(row));excluded.update(source_ids(params))
    available={s for s,l in labels.items() if l['vocal_class'] in ['vocal','no_vocal'] and s not in excluded}
    counts=Counter(labels[s]['vocal_class'] for s in available)
    if min(counts.get('vocal',0),counts.get('no_vocal',0))<32*len(names):
        receipt=dict(status='NEEDS_NEXT_APPROVED_512_BATCH',counts=dict(counts),cohorts_written=False,restoration_scores_read=0,pool_sha256=sha(cp))
        Path('outputs/v26/provenance/cohort_allocation_pending.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt));return
    options={s:[] for s in available}
    for row in frame['rows']:
        sid=row['source_id']
        if sid in available:options[sid].append(dict(row,**clean[sid],vocal_class=labels[sid]['vocal_class'],stratum='Combined' if '+' in row['group'] else row['group']))
    quotas16=dict(Amplitude=3,Dynamics=3,EQ=3,Reverb=3,Stereo=2,Combined=2);quotas48={k:8 for k in quotas16}
    payloads={}
    for name in names:
        ranked={d:sorted([s for s in available if labels[s]['vocal_class']==d],key=rank) for d in ['vocal','no_vocal']}
        if args.next_pair or batch2:
            pilot=select_feasible(available,labels,options,8,quotas16)
            scale=select_feasible(available-set(pilot),labels,options,24,quotas48)
        else:
            pilot=sorted(ranked['vocal'][:8]+ranked['no_vocal'][:8],key=rank)
            scale=sorted(ranked['vocal'][8:32]+ranked['no_vocal'][8:32],key=rank)
        ids=pilot+scale;rows=assign(pilot,options,quotas16)+assign(scale,options,quotas48)
        assert len(ids)==64 and len(set(ids))==64 and Counter(r['vocal_class'] for r in rows)==dict(vocal=32,no_vocal=32)
        assert not set(ids).intersection(excluded);available.difference_update(ids)
        note=Path('docs/v26/prereg')/('K1plus.md' if name=='k1plus' else name.upper()+'.md')
        payloads[name]=dict(status='LOCKED_FRESH_TRAIN_PAIRED_COHORT',item=name,utc=datetime.now(timezone.utc).isoformat(),dataset_revision=frame['dataset_revision'],seed=20261117,source_ids=ids,pilot_source_ids=pilot,rows=rows,selection='SHA256 rank within domain; balanced pilot16 prefix then48; allocation order '+', '.join(names),groups=dict(Counter(r['stratum'] for r in rows)),excluded_source_ids=sorted(excluded),input_pins=inputs+[dict(ref=str(note),sha256=sha(note))],sampling_frame_sha256=sha(cp),restoration_scores_read=0,metric_calls=0)
        if args.next_pair or batch2:payloads[name]['selection']='Lexicographically first SHA256-ranked source subset satisfying fixed domain and stratum quotas, pilot16 then48; metadata max-flow only; allocation order '+', '.join(names)
        if batch2:payloads[name].update(recruitment_batch=2,recruitment_owner='lquangnhtt')
        if name=='k1plus':payloads[name]['long_proxy_rows']=[dict(row,**clean[sid],vocal_class=labels[sid]['vocal_class']) for sid in pilot for row in sorted([r for r in frame['rows'] if r['source_id']==sid],key=lambda r:rank(r['id']))[:3]]
        if name=='k7':
            payloads[name]['long_proxy_rows']=[dict(row,**clean[sid],vocal_class=labels[sid]['vocal_class'],stratum='Combined' if '+' in row['group'] else row['group']) for sid in ids for row in sorted([r for r in frame['rows'] if r['source_id']==sid],key=lambda r:rank(r['id']))[:3]]
            assert Counter(r['source_id'] for r in payloads[name]['long_proxy_rows'])=={sid:3 for sid in ids}
    if len(names)==2:assert not set(payloads[names[0]]['source_ids']).intersection(payloads[names[1]]['source_ids'])
    for name,payload in payloads.items():targets[name].write_text(json.dumps(payload,indent=2)+'\n')
    print(json.dumps({name:dict(path=str(p),sha256=sha(p),sources=64,pilot=16) for name,p in targets.items()}))

if __name__=='__main__':main()
