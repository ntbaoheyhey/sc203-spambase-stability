"""Describe completed Step0 evidence without changing gates or aligning audio."""
from common import *
import csv
from collections import Counter
import numpy as np
import pandas as pd
from baseline_analysis import bootstrap


def main():
    ctx=launch('summarize-step0','scripts/v16/summarize_step0.py',parameters={
        'new_methods_scored':False,'alignment_applied':False,'bootstrap_reps':1000,'seed':20261108})
    guard=mutex('summarize-step0'); dest=OUT/'step0-summary';dest.mkdir()
    put(dest/'intent.json',{'utc':now(),'purpose':'audit all original lag and mechanism results',
        'no_gate_change':True,'no_source_exclusion':True,'no_clean_based_alignment':True})
    while not (OUT/'step0/result.json').exists():stop();time.sleep(20)
    upstream=read(OUT/'step0/result.json')
    rows=[read(p) for p in sorted((OUT/'step0').glob('*-result.json')) if p.name!='parity-result.json']
    assert len(rows)==upstream['completed']==1400
    pairs=['input_vae','vae_sonicmaster'];channels=['mono','left','right']
    table=[];pair_summaries={}
    for pair in pairs:
        for r in rows:
            z=r['lags'][pair];lags=[z[c]['lag_samples'] for c in channels]
            # For a shared integer shift k, all residual lags can be <=1 only if
            # these intervals intersect. This is a necessary, not sufficient, test.
            low=max(v-1 for v in lags); high=min(v+1 for v in lags)
            w=[x['lag_samples'] for x in z['windows']]
            table.append({'sample_id':r['sample_id'],'source_id':r['source_id'],'pair':pair,
                **{c+'_lag':z[c]['lag_samples'] for c in channels},
                **{c+'_correlation':z[c]['normalized_correlation'] for c in channels},
                'shared_shift_interval_empty':low>high,'shift_lower':low,'shift_upper':high,
                'window_min':min(w),'window_max':max(w),'window_unique_lags':len(set(w)),
                'silent_or_edge':any(z[c]['silent'] or z[c]['search_edge'] for c in channels)})
        part=[r for r in table if r['pair']==pair]
        pair_summaries[pair]={'files':len(part),'any_channel_lag_gt1':sum(any(abs(r[c+'_lag'])>1 for c in channels) for r in part),
            'shared_shift_interval_empty':sum(r['shared_shift_interval_empty'] for r in part),
            'left_right_lag_gap_gt2':sum(abs(r['left_lag']-r['right_lag'])>2 for r in part),
            'silent_or_edge':sum(r['silent_or_edge'] for r in part),
            'mono_lag_histogram':dict(sorted(Counter(r['mono_lag'] for r in part).items())),
            'window_lag_varies':sum(r['window_unique_lags']>1 for r in part)}
    pd.DataFrame(table).to_csv(dest/'lag_diagnostics.csv',index=False)
    mech=pd.DataFrame([dict(sample_id=r['sample_id'],source_id=r['source_id'],**r['mechanism']) for r in rows])
    mech['sv_minus_sx']=mech['sonicmaster_vae']-mech['sonicmaster_input']
    mechanism={k:bootstrap(mech.rename(columns={k:'value'})[['source_id','value']]) for k in
        ['sonicmaster_vae','sonicmaster_input','vae_input','sv_minus_sx']}
    mechanism['fraction_sv_gt_sx']=float((mech.sv_minus_sx>0).mean())
    mech.to_csv(dest/'mechanism.csv',index=False)
    parity_root=OUT/'local-only/kaggle-cpu-parity-collected-v2/parity50'
    checks=[c for p in sorted(parity_root.glob('*.json')) if p.name!='result.json' for c in read(p).get('checks',[])]
    fail=Counter(c['metric'] for c in checks if not c['pass_check'])
    parity={'samples':50,'checks':len(checks),'failed_by_metric':dict(fail),'status':read(parity_root/'result.json')['status'],
        'max_kl_x1000_abs_error':max(c['error'] for c in checks if c['metric']=='kl_x1000'),
        'source_receipt':artifact(parity_root/'result.json')}
    result={'utc':now(),'status':'BLOCKED','samples':1400,'lag_flags':upstream['lag_flagged_files'],
        'gate_allowed_files':14,'pair_diagnostics':pair_summaries,'mechanism':mechanism,'parity':parity,
        'vae_stochasticity':artifact(OUT/'vae-mode-check/result.json'),
        'new_methods_scored':False,'alignment_applied':False,'no_gate_change':True,
        'limitation':'Different channel or window argmax lags do not alone identify physical delay. A shared shift cannot satisfy every original lag when its interval is empty; no independent channel correction is applied.'}
    put(dest/'result.json',result)
    lines=['# B1 Step 0 checks — BLOCKED','',f'Verified at {result["utc"]}. All 1400 original samples retained. No B1 metrics or selection.', '',
        '## Format and VAE path','',
        'All branches: stereo 44.1 kHz PCM16. X/C have 1,323,000 frames; V/S have 1,320,960. '+
        'The committed support amendment uses prefix 1,320,960 for Step0. Original WAVs remain unchanged.', '',
        'The pinned GPU inference uses VAE encode.mode() for both V and SonicMaster conditioning. '+
        'One official-val file on MPS gives identical mode latents/decodes for seeds 0/0/1; sample() changes with seed. '+
        'This establishes the checked path, not all-device bitwise equivalence.', '',
        '## Alignment','',f'{result["lag_flags"]}/1400 files have at least one original channel/pair lag outside ±1 (or silent/edge). Limit is 14/1400. Gate FAIL.', '',
        '| Pair | Any channel >1 | L/R gap >2 | No shared shift satisfying mono/L/R ±1 | Varying local-window lag |',
        '|---|---:|---:|---:|---:|']
    for pair,z in pair_summaries.items():lines.append(f'| {pair} | {z["any_channel_lag_gt1"]} | {z["left_right_lag_gap_gt2"]} | {z["shared_shift_interval_empty"]} | {z["window_lag_varies"]} |')
    lines += ['',result['limitation'],'',
        'A per-channel shift would change stereo timing. It is not silently treated as a format repair. '+
        'No threshold was relaxed and no difficult sample removed. A defensible alignment protocol still needs to be demonstrated.', '',
        '## Mechanism (existing signals only)','', '| Contrast | Mean mel-SSIM or delta | 95% source CI |','|---|---:|---|']
    for key,z in mechanism.items():
        if isinstance(z,dict):lines.append(f'| {key} | {z["mean"]:.6f} | [{z["ci_low"]:.6f}, {z["ci_high"]:.6f}] |')
    lines += ['',f'S is closer to V than X on {100*mechanism["fraction_sv_gt_sx"]:.2f}% of samples. '+
        'Spectral similarity supports a descriptive shared-codec hypothesis; it does not prove multiplicative cancellation or B1 efficacy.', '',
        '## Baseline evaluator parity','',
        f'Kaggle CPU: 50 samples / {len(checks)} checks; failures by metric: {dict(fail)}. '+
        f'Max KL×1000 absolute difference {parity["max_kl_x1000_abs_error"]:.10g}. The locked 1e-6 relative gate remains FAIL.', '',
        'Package versions match the original reported versions. Function ASTs match for the metric functions; '+
        'the source-file byte difference is in top-level print encoding, not the computed metric. '+
        'Float32 mean/log/FFT/BLAS behavior remains a candidate cause, not a verified attribution. '+
        'No replacement metric or numerical correction has been authorized by this diagnostic.', '',
        f'Evidence: `{dest}/result.json`, `lag_diagnostics.csv`, `mechanism.csv`; `step0/result.json`; `vae-mode-check/result.json`.']
    (DOCS/'B1_STEP0_CHECKS.md').write_text('\n'.join(lines)+'\n')
    record(ctx,'v16_step0_summary',[dest/'result.json',dest/'lag_diagnostics.csv',dest/'mechanism.csv',DOCS/'B1_STEP0_CHECKS.md'],
        status='BLOCKED',seed=20261108,split='official_test')
    print(json.dumps({k:result[k] for k in ['status','samples','lag_flags','pair_diagnostics']}),flush=True)


if __name__=='__main__':main()
