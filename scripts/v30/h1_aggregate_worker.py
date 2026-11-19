"""Full-cohort H1 analysis with paired source draws; execution only on Kaggle."""
import hashlib
import itertools
import json
from pathlib import Path
import time
from package_h1 import sha

ARMS = ['C', 'X', 'S_off', 'S_on', 'P5']
REGIONS = ['head', 'tail', 'whole']
METRICS = ['pq', 'visqol', 'mel_ssim', 'kl']
CONTRASTS = {'P5_minus_S_off': ('P5', 'S_off'), 'S_on_minus_P5': ('S_on', 'P5'),
             'S_on_minus_S_off': ('S_on', 'S_off')}
MARGINS = dict(visqol=-.02, pq=-.05, mel_ssim=-.005, kl=.05, fad=.02)


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def main(spec):
    assert Path('/kaggle/input').is_dir() and spec['account']=='aajayagh'
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    import numpy as np
    from threadpoolctl import threadpool_limits
    from pinned_fad import frechet_distance
    for name, digest in spec['source_hashes'].items():
        assert sha(name)==digest
    started=time.perf_counter(); ids=spec['source_ids']; assert len(ids)==len(set(ids))==64
    index=np.random.default_rng(20261119).integers(64,size=(10000,64))
    index_sha=hashlib.sha256(index.astype('<i8').tobytes()).hexdigest()
    out=Path('h1-aggregate'); out.mkdir(exist_ok=False)
    scalar={}; embedding={}; missing=[]; covered=[]; binding=None
    for part in spec['parts']:
        hits=[p for p in Path('/kaggle/input').rglob('h1-score/result.json') if sha(p)==part['sha256']]
        assert len(hits)==1; path=hits[0]; result=json.loads(path.read_text())
        assert result['status']=='COMPLETE_H1_SCORE' and result['source_ids']==part['source_ids']
        assert result['cohort_sha256']==spec['cohort_sha256'] and result['prereg_sha256']==spec['prereg_sha256']
        assert result['source_hashes']==spec['scorer_source_hashes']
        if binding is None: binding=result['evaluator_binding']
        assert result['evaluator_binding']==binding==spec['evaluator_binding']
        covered.extend(result['source_ids'])
        for pin in result['files']:
            p=path.parent/pin['path']; assert sha(p)==pin['sha256']
            if pin['path']=='missing.jsonl': missing.extend(json.loads(line) for line in p.read_text().splitlines())
            if not pin['path'].startswith(('rows/','embeddings/')): continue
            for line in p.read_text().splitlines():
                row=json.loads(line); sid=row['source_id']
                assert sid in part['source_ids'] and row['arm'] in ARMS and row['region'] in REGIONS
                assert row['domain']==spec['items'][sid]['vocal_class']
                key=(sid,row['arm'],row['aligned'],row['region'])
                target=embedding if pin['path'].startswith('embeddings/') else scalar
                assert key not in target; target[key]=row
    assert covered==ids and len(set(covered))==64
    expected=set(itertools.product(ids,ARMS,[False,True],REGIONS))
    assert set(scalar)<=expected and set(embedding)<=expected
    # Missing evidence stays missing; no subgroup or available-case primary release.
    def summary(values):
        values=np.asarray(values,dtype=np.float64); assert values.shape==(64,)
        good=np.isfinite(values); n=int(good.sum())
        base=dict(n=n,expected_n=64,missing_ids=[sid for sid,ok in zip(ids,good) if not ok],
            seed=20261119,bootstrap_draws=10000,indices_sha256=index_sha,unit='source')
        if n!=64: return dict(base,mean=None,ci95=None,status='INCOMPLETE_FIXED_COHORT')
        means=values[index].mean(axis=1)
        return dict(base,mean=float(values.mean()),ci95=np.quantile(means,[.025,.975]).tolist(),status='COMPLETE')
    def values(arm,aligned,region,metric):
        return np.asarray([scalar.get((sid,arm,aligned,region),{}).get(metric,np.nan)
            for sid in ids],dtype=np.float64)
    tables=[]; contrasts={}; group_tables=[]
    for mode,aligned in [('raw',False),('aligned',True)]:
        contrasts[mode]={name:{} for name in CONTRASTS}
        for region,metric in itertools.product(REGIONS,METRICS):
            for arm in ARMS:
                tables.append(dict(mode=mode,region=region,metric=metric,arm=arm,**summary(values(arm,aligned,region,metric))))
            for name,(left,right) in CONTRASTS.items():
                delta=values(left,aligned,region,metric)-values(right,aligned,region,metric)
                contrasts[mode][name].setdefault(region,{})[metric]=summary(delta)
                for column in ['group','vocal_class']:
                    for label in sorted({r[column] for r in spec['items'].values()}):
                        selected=[i for i,sid in enumerate(ids) if spec['items'][sid][column]==label]
                        x=delta[selected]; valid=np.isfinite(x)
                        group_tables.append(dict(mode=mode,region=region,metric=metric,contrast=name,
                            column=column,label=label,n=int(valid.sum()),expected_n=len(selected),
                            mean=float(x.mean()) if valid.all() else None,ci95=None,
                            descriptive_only=True,missing_ids=[ids[selected[i]] for i in range(len(selected)) if not valid[i]]))
    runtime=spec['runtime']; assert [r['source_id'] for r in runtime['rows']]==ids
    runtime_values={arm:np.asarray([r['arms'][arm] for r in runtime['rows']],dtype=np.float64)
        for arm in ['S_off','S_on','P5']}
    runtime_summary=dict(per_arm={a:summary(v) for a,v in runtime_values.items()},
        contrasts={name:summary(runtime_values[a]-runtime_values[b]) for name,(a,b) in CONTRASTS.items()},
        hardware=runtime['hardware'],model_load_s_by_job=runtime['model_load_s_by_job'],
        final_unused_carry_in_pr5=True,
        interpretation='Implementation path including export and retained final carry, not isolated clock cost')
    runtime_complete=all(r['n']==64 and r['ci95'] is not None for r in runtime_summary['per_arm'].values())
    fad={mode:{} for mode in ['raw','aligned']}; points={}; matrices={}; draws={}
    for mode,aligned in [('raw',False),('aligned',True)]:
        matrices[mode]={}
        for arm in ['C','S_off','S_on','P5']:
            rows=[embedding.get((sid,arm,aligned,'whole'),{}).get('embedding') for sid in ids]
            if all(r is not None for r in rows):
                array=np.asarray(rows,dtype=np.float64)
                assert array.ndim==2 and array.shape[0]==64 and np.isfinite(array).all()
                matrices[mode][arm]=array
        if len(matrices[mode])!=4:
            for name in CONTRASTS: fad[mode][name]=dict(n=0,mean=None,ci95=None,status='INCOMPLETE_FIXED_COHORT')
            continue
        group=matrices[mode]
        points[mode]={a:frechet_distance(group[a],group['C']) for a in ['S_off','S_on','P5']}
        draws[mode]={a:[] for a in ['S_off','S_on','P5']}
    with threadpool_limits(limits=2), (out/'fad-draws.jsonl').open('w') as stream:
        for draw,ix in enumerate(index):
            record=dict(draw=draw)
            for mode in draws:
                group=matrices[mode]
                record[mode]={a:float(frechet_distance(group[a][ix],group['C'][ix])) for a in draws[mode]}
                for arm,value in record[mode].items(): draws[mode][arm].append(value)
            stream.write(json.dumps(record,allow_nan=False)+'\n')
            if (draw+1)%1000==0: print('H1_FAD_DRAWS_COMPLETE',draw+1,flush=True)
    for mode in draws:
        for name,(a,b) in CONTRASTS.items():
            delta=np.asarray(draws[mode][a])-np.asarray(draws[mode][b])
            fad[mode][name]=dict(n=64,mean=float(points[mode][a]-points[mode][b]),
                ci95=np.quantile(delta,[.025,.975]).tolist(),arm_points=points[mode],
                status='COMPLETE',draws=10000,seed=20261119,indices_sha256=index_sha,
                estimate_kind='cohort_FAD_difference',engine='pinned_reference',finite_sample_bias_removed=False)
    decisions={}
    for mode in ['raw','aligned']:
        block=contrasts[mode]['P5_minus_S_off']; f=fad[mode]['P5_minus_S_off']
        required=[block['tail'][m] for m in ['pq','visqol']]+[block['whole'][m] for m in METRICS]+[f]
        complete=runtime_complete and all(r.get('n')==64 and r.get('ci95') is not None for r in required)
        if not complete:
            decisions[mode]=dict(verdict='INCOMPLETE',reason='Missing fixed-cohort metric, FAD or runtime evidence')
            continue
        gains=[m for m in ['pq','visqol'] if block['tail'][m]['ci95'][0]>0]
        ni={m:(block['whole'][m]['ci95'][1]<=MARGINS[m] if m=='kl'
            else block['whole'][m]['ci95'][0]>=MARGINS[m]) for m in METRICS}
        ni['fad']=f['ci95'][1]<=MARGINS['fad']
        decisions[mode]=dict(verdict='WIN' if gains and all(ni.values()) else 'NULL',
            winning_endpoints=gains,whole_noninferiority=ni,margins=MARGINS,
            reason='Tail superiority and all five whole NI' if gains and all(ni.values()) else 'Complete cohort did not meet locked rule')
    assert spec['alias_verified_source_ids']==ids
    write(out/'scalar-tables.json',tables);write(out/'group-tables.json',group_tables);write(out/'missing.json',missing)
    write(out/'result.json',dict(status='COMPLETE_H1_AGGREGATE',study='H1',source_ids=ids,n_sources=64,
        source_hashes=spec['source_hashes'],cohort_sha256=spec['cohort_sha256'],prereg_sha256=spec['prereg_sha256'],
        evaluator_binding=binding,bootstrap_draws=10000,seed=20261119,indices_sha256=index_sha,
        official_split='train',fresh_test_accessed=False,embedding_transport=False,
        incremental=dict(verdict='NULL_STRUCTURAL_IDENTICAL_PLAN',n_sources=64,delta=0,ci95=[0,0],
            uncertainty_basis='Algebraic alias after exact plan verification, no simulated bootstrap'),
        upstream_fix=dict(verdict=decisions['raw']['verdict'],raw=decisions['raw'],aligned_sensitivity=decisions['aligned']),
        contrasts=contrasts,fad=fad,runtime=runtime_summary,
        files=[dict(path=p.name,sha256=sha(p)) for p in sorted(out.iterdir()) if p.is_file()],
        model_calls=0,metric_calls=0,bootstrap_calls=1,wall_s=time.perf_counter()-started,
        limitations=['Reused TRAIN64, not fresh confirmation','Pointwise intervals, not family-wise error control',
            'Common prefix excludes final2040 source samples','Alias does not establish identity at other lengths',
            'No human listening; metric change is not validated perceptual improvement']))


if __name__=='__main__': raise RuntimeError('Use committed Kaggle package')
