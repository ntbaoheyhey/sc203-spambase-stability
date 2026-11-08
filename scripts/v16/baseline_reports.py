"""Close baseline fidelity/clipping reports using existing evidence only."""
from common import *
import pandas as pd
import numpy as np
from baseline_analysis import bootstrap


def main():
    ctx=launch('baseline-reports','scripts/v16/baseline_reports.py',parameters={'bootstrap':1000,'seed':20261108,'new_methods_scored':False})
    guard=mutex('baseline-reports');dest=OUT/'baseline-reports';dest.mkdir()
    light=OUT/'local-only/run1400_handoff_light'
    put(dest/'intent.json',{'utc':now(),'inputs':[artifact(light/'raw_metrics/evaluation/per_sample.csv'),
        artifact(light/'manifest1400.csv')],'B1_cells':'not computed; Step0/parity closed'})
    meta=pd.read_csv(light/'manifest1400.csv',dtype={'source_id':str}).set_index('sample_id')
    scores=pd.read_csv(light/'raw_metrics/evaluation/per_sample.csv',dtype={'source_id':str})
    scores=scores[scores.metric=='ssim'].pivot(index=['sample_id','source_id'],columns='branch',values='value').reset_index()
    groups={'All':set(meta.index)}
    for k in ['Single','Double','Triple']:groups[k]=set(meta[meta.degradation_group==k].index)
    for attr in sorted(set(';'.join(meta.degradations_specifics).split(';'))):
        groups['type:'+attr]=set(meta[[attr in s.split(';') for s in meta.degradations_specifics]].index)
    budget=[]
    for name,ids in groups.items():
        frame=scores[scores.sample_id.isin(ids)].copy()
        frame['codec_V_minus_X']=frame.vae-frame.input
        frame['restoration_S_minus_V']=frame.sonicmaster-frame.vae
        frame['total_S_minus_X']=frame.sonicmaster-frame.input
        values={key:bootstrap(frame[['source_id',key]].rename(columns={key:'value'})) for key in
            ['input','vae','sonicmaster','codec_V_minus_X','restoration_S_minus_V','total_S_minus_X']}
        budget.append(dict(group=name,values=values,B1_recovery=None,B1_status='NOT_SCORED_GATE_CLOSED'))
    put(dest/'fidelity_budget.json',{'utc':now(),'groups':budget,'source_resamples':1000,'seed':20261108,
        'input_scores':'original teammate per-sample SSIM; original branch support','B1_scored':False})
    lines=['# Fidelity budget — original run1400 baselines','',
        'Verified: original per-sample metrics, 200 official-test sources ×7 variants; no baseline metric recomputation. '+
        '1000 source bootstrap resamples, seed20261108. The two deltas telescope numerically but do not identify independent causal components.', '',
        'B1 recovery is not available: Step0 alignment and evaluator parity remain closed. '+
        'All predefined types are reported, including types with less evidence.', '',
        '| Group | N samples/sources | X | V | S | Codec V−X [95% CI] | Restoration S−V [95% CI] | B1 recovery |',
        '|---|---:|---:|---:|---:|---|---|---|']
    for row in budget:
        z=row['values'];a=z['codec_V_minus_X'];b=z['restoration_S_minus_V'];n=z['input']
        lines.append(f'| {row["group"]} | {n["n_samples"]}/{n["n_sources"]} | {n["mean"]:.4f} | {z["vae"]["mean"]:.4f} | {z["sonicmaster"]["mean"]:.4f} | {a["mean"]:+.4f} [{a["ci_low"]:+.4f}, {a["ci_high"]:+.4f}] | {b["mean"]:+.4f} [{b["ci_low"]:+.4f}, {b["ci_high"]:+.4f}] | NOT SCORED |')
    lines += ['',f'Evidence: `{dest}/fidelity_budget.json`. Original branch lengths differ; these reproduce the original baseline support, not an aligned/common-support B1 comparison.']
    (DOCS/'FIDELITY_BUDGET.md').write_text('\n'.join(lines)+'\n')
    while not (OUT/'clip-audit-dtypefix/result.json').exists():stop();time.sleep(20)
    clip=read(OUT/'clip-audit-dtypefix/result.json');assert clip['status']=='PASS'
    records=clip['records'];df=pd.DataFrame([dict(dataset=r['dataset'],sample_id=r['sample_id'],source_id=r['source_id'],branch=r['branch'],
        original=r['original_published'],canonical_original=r['original_support']['upstream'],canonical_common=r['common_support']['upstream'],
        same_wav_difference=r['original_support']['same_wav_abs_difference']) for r in records])
    summaries=[]
    for (dataset,branch),frame in df.groupby(['dataset','branch']):
        summaries.append(dict(dataset=dataset,branch=branch,n_samples=len(frame),n_sources=frame.source_id.nunique(),
            original=float(frame.original.mean()),canonical_original=float(frame.canonical_original.mean()),
            canonical_common=float(frame.canonical_common.mean()),
            max_same_wav_implementation_difference=float(frame.same_wav_difference.max())))
    overlap=set(df[df.dataset=='run1400'].sample_id)&set(df[df.dataset=='R2-alt474'].sample_id)
    paired=[]
    for branch in ['input','sonicmaster']:
        a=df[(df.dataset=='run1400')&(df.branch==branch)&df.sample_id.isin(overlap)].set_index('sample_id')
        b=df[(df.dataset=='R2-alt474')&(df.branch==branch)&df.sample_id.isin(overlap)].set_index('sample_id').loc[a.index]
        for support in ['canonical_original','canonical_common']:
            delta=pd.DataFrame({'source_id':a.source_id,'value':b[support]-a[support]})
            paired.append(dict(branch=branch,support=support,gpu_mean=float(a[support].mean()),mac_mean=float(b[support].mean()),**bootstrap(delta)))
    result={'utc':now(),'status':'PASS','summaries':summaries,'overlap':paired,
        'canonical':'upstream squared-power spectral flatness; librosa default power=2; mean linear difference x1000',
        'two_implementations_same_waveform_max_difference':clip['implementation_difference_max'],
        'old_numbers_retained':True,'paper_absolute_clipping_reproduced':False}
    put(dest/'clipping_summary.json',result);df.to_csv(dest/'canonical_clip_per_sample.csv',index=False)
    lines=['# Canonical clipping evaluator audit','',
        'Verified: both implementations give identical results on the same WAVs after matching dtype and support. '+
        'The full-cohort roughly14× discrepancy is not an implementation or ×1000 scaling mismatch. '+
        'The cohorts have different source/variant/degradation composition; matched-pair results below are far closer.', '',
        '## Canonical definition','',
        'Use the unchanged upstream function: STFT n_fft2048/hop512, squared magnitude input S, '+
        'librosa.spectral_flatness(S=S) with default power2, mean over frames, absolute difference to clean, ×1000. '+
        'Thus the flatness operation effectively acts on fourth-power magnitudes. Both code paths share this convention. '+
        'This is a spectral proxy, not the fraction of clipped samples. No evidence here authorizes changing the paper metric.', '',
        'Default upstream soundfile loading yields float64. A float32/float64 mismatch caused the first local audit to fail; '+
        'that FAIL is retained. The subsequent dtype-matched audit scores all explicitly clip-labelled rows of both runs.', '',
        '| Run | Branch | N samples/sources | Historical | Canonical original support | Canonical common support |',
        '|---|---|---:|---:|---:|---:|']
    for z in summaries:lines.append(f'| {z["dataset"]} | {z["branch"]} | {z["n_samples"]}/{z["n_sources"]} | {z["original"]:.9f} | {z["canonical_original"]:.9f} | {z["canonical_common"]:.9f} |')
    lines+=['','Matched source+variant pairs (Mac−GPU):','', '| Branch/support | N | Mean delta [95% source CI] | GPU mean | Mac mean |','|---|---:|---|---:|---:|']
    for z in paired:lines.append(f'| {z["branch"]}/{z["support"]} | {z["n_sources"]} | {z["mean"]:+.9g} [{z["ci_low"]:+.9g}, {z["ci_high"]:+.9g}] | {z["gpu_mean"]:.9g} | {z["mac_mean"]:.9g} |')
    lines += ['',f'Max same-WAV implementation difference: {clip["implementation_difference_max"]:.12g}. '+
        'Residual matched-pair differences include PCM quantization, support and inference; this is not an isolated device experiment. '+
        'Original values remain historical; the canonical columns supersede them for future comparable analysis. '+
        'Matching the two team evaluators does not reproduce the much larger absolute clipping value reported by the paper.', '',
        f'Evidence: `{dest}/clipping_summary.json`, `canonical_clip_per_sample.csv`, `clip-audit-dtypefix/result.json`.']
    (DOCS/'CLIP_EVALUATOR_UNIFIED.md').write_text('\n'.join(lines)+'\n')
    record(ctx,'v16_baseline_reports',[dest/'fidelity_budget.json',dest/'clipping_summary.json',dest/'canonical_clip_per_sample.csv',
        DOCS/'FIDELITY_BUDGET.md',DOCS/'CLIP_EVALUATOR_UNIFIED.md'],seed=20261108,split='official_test',status='complete')
    print(json.dumps({'status':'complete','fidelity_groups':len(budget),'clipping_records':len(df)}),flush=True)


if __name__=='__main__':main()
