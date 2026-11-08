"""Diagnose source-paired FAD subsampling using cached baseline embeddings only."""
from common import *
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from baseline_analysis import frechet


def main():
    ctx=launch('fad-reference-coupling',__file__,parameters=dict(
        source_counts=[14,29,57,100,143,200],seeds=list(range(20261108,20261113)),
        reference_design='independent source subsets from the same finite200source pool',
        candidate_subset='exact same fixed subsets as existing paired FAD analysis',
        reference_seed_salt=160011,reference_repeats_per_source=7,
        selection=False,new_embeddings=False,new_methods_scored=False,threads=2))
    guard=mutex('fad-reference-coupling');limits=threadpool_limits(limits=2)
    dest=OUT/'fad-reference-coupling';dest.mkdir()
    light=OUT/'local-only/run1400_handoff_light'
    mp=light/'manifest1400.csv';ep=light/'raw_metrics/fad_pq/clap_embeddings.npz'
    paired_path=OUT/'baseline-analysis/fad_vs_n.csv'
    prior=read(OUT/'baseline-analysis/intent.json')['inputs']
    assert all(artifact(p)==next(x for x in prior if x['path']==str(p)) for p in [mp,ep])
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        inputs=[artifact(mp),artifact(ep),artifact(paired_path)],
        implementation=artifact('scripts/v16/baseline_analysis.py'),
        hypothesis='Pairing the reference source subset with the processed subset may change the finite-pool FAD size curve. An independent reference diagnoses composition effects, not population bias or a corrected paper score.'))
    meta=pd.read_csv(mp,dtype={'source_id':str});sources=sorted(meta.source_id.unique())
    assert len(meta)==1400 and len(sources)==200 and set(meta.groupby('source_id').size())=={7}
    archive=np.load(ep,allow_pickle=False)
    clean={s:archive[s+'::clean'] for s in sources}
    waves={b:np.stack([archive[sid+'::'+b] for sid in meta.sample_id]) for b in ['input','vae','sonicmaster']}
    old=pd.read_csv(paired_path);records=[];draws=[];full_checks=[]
    for ns in ctx['parameters']['source_counts']:
        for seed in ctx['parameters']['seeds']:
            stop()
            chosen=set(np.random.default_rng(seed).choice(sources,ns,replace=False))
            refs=list(np.random.default_rng(np.random.SeedSequence([seed,ns,160011])).choice(sources,ns,replace=False))
            use=np.array([s in chosen for s in meta.source_id])
            target=np.repeat(np.stack([clean[s] for s in refs]),7,axis=0)
            candidate_clean=np.stack([clean[s] for s in meta.source_id[use]])
            draws.append(dict(n_sources=ns,seed=seed,candidate_sources=sorted(chosen),reference_sources=sorted(refs),
                overlap_sources=len(chosen&set(refs))))
            clean_distance=frechet(candidate_clean,target)
            for branch,array in waves.items():
                value=frechet(array[use],target)
                prior_row=old[(old.n_sources==ns)&(old.seed==seed)&(old.branch==branch)]
                assert len(prior_row)==1
                previous=float(prior_row.iloc[0].fad)
                records.append(dict(branch=branch,seed=seed,n_sources=ns,n_samples=int(use.sum()),
                    reference_overlap_sources=len(chosen&set(refs)),paired_fad=previous,
                    independent_reference_fad=value,independent_minus_paired=value-previous,
                    clean_composition_fad=clean_distance))
                if ns==200:
                    full_checks.append(dict(branch=branch,seed=seed,error=abs(value-previous),passed=abs(value-previous)<1e-6))
            print(json.dumps(dict(n_sources=ns,seed=seed,completed=len(records))),flush=True)
    frame=pd.DataFrame(records);frame.to_csv(dest/'comparison.csv',index=False)
    put(dest/'source_subsets.json',draws)
    sizes=[];fits=[]
    for (branch,ns),group in frame.groupby(['branch','n_sources']):
        sizes.append(dict(branch=branch,n_sources=int(ns),n_samples=int(group.n_samples.iloc[0]),
            paired_mean=float(group.paired_fad.mean()),independent_mean=float(group.independent_reference_fad.mean()),
            difference_mean=float(group.independent_minus_paired.mean()),
            independent_range=[float(group.independent_reference_fad.min()),float(group.independent_reference_fad.max())],
            clean_composition_mean=float(group.clean_composition_fad.mean())))
    for branch,group in frame.groupby('branch'):
        fit={}
        for design,column in [('paired','paired_fad'),('independent_reference','independent_reference_fad')]:
            slope,intercept=np.polyfit(1/group.n_samples,group[column],1)
            prediction=intercept+slope/group.n_samples
            fit[design]=dict(slope=float(slope),intercept=float(intercept),
                r2=float(1-((group[column]-prediction)**2).sum()/((group[column]-group[column].mean())**2).sum()))
        fits.append(dict(branch=branch,**fit))
    result=dict(utc=now(),status='DIAGNOSTIC_COMPLETE',baseline_pairs=len(records),sizes=sizes,fits=fits,
        full_pool_checks=full_checks,all_full_pool_checks_pass=all(r['passed'] for r in full_checks),
        clean_used='cached embeddings only',new_embeddings=False,new_methods_scored=False,
        limitations=['Finite population of200sources; independent draws may overlap.',
                    'Five seeds describe sensitivity, not a confidence interval.',
                    'At full pool both designs coincide; neither extrapolation is an unbiased population estimate.',
                    'No replacement of original FAD, paper comparison, or success threshold.'])
    put(dest/'result.json',result)
    record(ctx,'v16_fad_reference_coupling',[dest/'intent.json',dest/'comparison.csv',dest/'source_subsets.json',dest/'result.json'],
        status=result['status'],split='official_test_existing_baselines',seed=20261108)
    assert result['all_full_pool_checks_pass']
    print(json.dumps(dict(status=result['status'],fits=fits,full_pool_checks_pass=True)))


if __name__=='__main__':main()
