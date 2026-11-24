"""Plots and prose generated from the validation-only audit artifacts."""
import argparse
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from common import OUT, artifact, now, read

ROOT=OUT/'v18/comp-audit-v2'
FIG=Path('docs/v16/figures/v18')
BRANCHES=('X','V','S','B1-0','B1-C','outer')


def plots(d):
    FIG.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    cases={f['sample_id']:f for f in d['figures']}
    order=d['selected_cases']['worst']+d['selected_cases']['median']
    fig,axes=plt.subplots(2,3,figsize=(15,8),constrained_layout=True)
    colors=dict(C='#111827',X='#9ca3af',V='#b45309',S='#2563eb',**{'B1-0':'#16a34a','B1-C':'#9333ea','outer':'#dc2626'})
    for ax,sid in zip(axes.flat,order):
        f=cases[sid]
        for branch in ('C','X','S','B1-0','B1-C','outer'):
            v=f['features'][branch]['envelope'];t=(np.arange(len(v))*1024+1024)/44100
            ax.plot(t,v,label=branch,color=colors[branch],linewidth=1.1 if branch in ('C','S','outer') else .7,alpha=.85)
        ax.set_title(sid+' / '+f['category']);ax.set_xlabel('Time (s)');ax.set_ylabel('Mono short-time RMS')
        ax.grid(alpha=.15)
    handles,labels=axes.flat[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='outside lower center',ncol=6)
    fig.suptitle('Validation compression: three worst and three median outer predictions',fontsize=15)
    fig.savefig(FIG/'comp_envelopes.png',dpi=160);fig.savefig(FIG/'comp_envelopes.pdf');plt.close(fig)
    fig,axes=plt.subplots(2,3,figsize=(15,8),constrained_layout=True)
    for ax,sid in zip(axes.flat,order):
        f=cases[sid];r=f['ratio_detail'][0]
        series={'C/X target':r['target_gain_C_over_X'],'raw S/V':r['gains']['raw'],
            'clamped':r['gains']['clamped'],'smoothed':r['gains']['smoothed']}
        for label,y in series.items():
            ax.plot(np.arange(len(y))*512/44100,np.maximum(y,1e-8),label=label,linewidth=1)
        ax.set_yscale('log');ax.set_title(sid+' / '+f['category']);ax.set_xlabel('Time (s)')
        ax.set_ylabel('Energy-weighted gain (left channel)');ax.grid(alpha=.15)
    handles,labels=axes.flat[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='outside lower center',ncol=4)
    fig.suptitle('Descriptive STFT gain audit: original fold settings, no retuning',fontsize=15)
    fig.savefig(FIG/'comp_gain.png',dpi=160);fig.savefig(FIG/'comp_gain.pdf');plt.close(fig)


def main():
    p=argparse.ArgumentParser();p.add_argument('--plots-only',action='store_true');a=p.parse_args()
    d=read(ROOT/'mechanism.json');assert d['status']=='PASS'
    plots(d)
    if a.plots_only:return
    ledger=read(ROOT/'ledger.json');controls=read(ROOT/'controls.json')
    assert ledger['status']==controls['status']=='PASS'
    outer=read(OUT/'completed-validation-analysis/outer-procedure.json')['pooled']
    g=next(g for g in outer['guard']['attributes'] if g['attribute']=='comp')
    rows=d['samples']
    mean=lambda b,k:float(np.mean([r['features'][b][k] for r in rows]))
    body=f'''# v18 compression guard diagnosis — validation only

Verdict: **NO MEASUREMENT BUG FOUND; REAL EFFECT UNDER THE LOCKED METRIC**.
The outer-CV compression guard remains {g['normalized_deterioration']:.9f}, above 0.05.
No scientific metric, threshold, score, route, normalizer or selection procedure was changed.
Under v18 section 3c, any C* selected by this procedure is **exploratory**.
This is a software/measurement audit and descriptive mechanism analysis, not proof
that this amplitude-sensitive proxy captures every perceptual property of compression.

## 3a — measurement and identity

The unchanged upstream function `dynamic_range_std` frames mono audio into 2048
samples with hop 1024, computes linear-amplitude RMS per frame, then its population
standard deviation. `evaluate_sample` reports `abs_error_after = abs(d(C)-d(Y))`.
The canonical `upstream_runtime.attributes` calls that exact upstream function and
selects its absolute error, with **no comp scaling**. Only clip is multiplied by
1000; this is unrelated to comp. Clean C is the reference, not X or S. Larger
absolute error is worse; the guard compares candidate error minus S error.

The independent controls use an explicitly specified hard-knee synthetic compressor,
identity, and gains 0.5 and 2. Independent frame arithmetic, upstream evaluator and
wrapper agree within 1e-12 in every control. These checks require no observed guard
to pass. PCM file/in-memory exports are byte-identical, including out-of-range
samples; asymmetric stereo controls retain channel order. A synthetic test verifies
the fitting-only normalizer and positive-part-after-mean ordering.

| Synthetic case | Independent answer | Upstream | Wrapper |
|---|---:|---:|---:|
'''
    for r in controls['synthetic']:
        body+=f"| {r['case']} | {r['independent']:.12f} | {r['upstream']:.12f} | {r['wrapped']:.12f} |\n"
    body+=f'''
The preregistration defines mean absolute-error deterioration divided by input X
error, with positive part after attribute averaging. The prospective selection
protocol further requires fitting-only denominators. Crossfit uses each held-out
sample's own training-fold mean X error: `max(0, mean((eY-eS)/D_train))`.
This is dimensionless, sample-weighted, without a percentage or x1000 multiplier.
The same-cohort diagnostic ratio need not equal this crossfit guard. Denominator
floor stays 1e-6; mean limit 0.02; supported-attribute limit 0.05. No relative error
with respect to clean C, per-sample positive-part or held-out normalization was substituted.

All 28 compression samples (27 sources) are official validation. Their four input
files were checked against pinned SHA256 hashes, sample/variant-specific paths,
44100 Hz, stereo L/R, PCM16 and original lengths. Every diagnostic uses the first
1,320,960 frames, without resampling, alignment or channel reordering. X/C original
files contain 1,323,000 frames; V/S contain 1,320,960. The complete final-union audit
checks {ledger['unique_metric_receipts_checked']} unique persisted compression-sample
metric receipts across all 147 available configurations, their clean references,
input/PCM/render identities, runtime and bundle scores. Three unavailable configurations
are explicitly retained without imputation or repetition. The reconstructed outer
output PCM and NPY hashes match all {d['pcm_hash_checks']} applicable stored receipts;
the other two predictions use S directly. Independent X/S/outer feature arithmetic
matches their cached compression errors within 1e-12 for all 28 samples.

The metric **is level-sensitive by its upstream definition**: d(gY)=|g|d(Y).
Level changes are therefore part of its measured error; gain-normalizing outputs
would change the registered metric and is not a justified fix. Mean RMS across
these 28 samples is C={mean('C','rms'):.6f}, S={mean('S','rms'):.6f}, and outer
choice={mean('outer','rms'):.6f}. B1 and S use the same clip-to-[-1,1] followed by
libsndfile PCM16 export; the fact that some B1 floats exceed that range is an
algorithmic outcome, not unequal export. No level matching was added.

## 3b — descriptive mechanism, no new selection

All evaluated configurations' per-sample comp errors and associations with alpha,
time/frequency width, clamp and transfer are in `comp-audit-v2/ledger.json`.
Fixed B1-0/B1-C below mean alpha=1, widths=1, clamp=30; these validation-only
diagnostic reconstructions are outside the sampled search and never feed selection.
Only independent features were computed; no official scorer, PQ model, score-cache
write or new trial was invoked. Outer selected audio is reconstructed only after
matching its retained identities. Real-data feature arithmetic is not used to
replace any cached scientific score.

| Branch | Mean comp error | Mean RMS | Mean crest dB | Mean envelope correlation with C |
|---|---:|---:|---:|---:|
'''
    for b in BRANCHES:
        body+=f"| {b} | {mean(b,'comp_error'):.9f} | {mean(b,'rms'):.6f} | {mean(b,'crest_db'):.4f} | {mean(b,'envelope_correlation_C'):.6f} |\n"
    body+='\nAll 28 samples are retained:\n\n| Sample | X | V | S | Fixed B1-0 | Fixed B1-C | Outer choice |\n|---|---:|---:|---:|---:|---:|---:|\n'
    for r in rows:body+='| '+r['sample_id']+' | '+' | '.join(f"{r['features'][b]['comp_error']:.7f}" for b in BRANCHES)+' |\n'
    body+='\nParameter associations (Spearman with signed crossfit comp deterioration; no causal or significance claim):\n\n| Transfer subset | n | alpha | time width | frequency width | clamp |\n|---|---:|---:|---:|---:|---:|\n'
    for name,r in ledger['associations'].items():
        body+='| '+name+' | '+str(r['n'])+' | '+' | '.join('undefined' if r['spearman'][k] is None else f"{r['spearman'][k]:+.5f}" for k in ('alpha','time_width','frequency_width','clamp_factor'))+' |\n'
    body+='''
These associations use the fixed sampled union, including infeasible evaluations.
Parameter values, routes and fold choices are confounded; they do not establish
the effect of changing one knob. No configuration was added or retuned for this audit.

The three worst cases are ranked by signed normalized outer error deterioration;
the three median cases are ascending ranks 13–15 of 28 (deterministic sample-ID
tie-break). This descriptive choice was fixed in the audit script before rendering.
Both channels' numeric envelopes/gain records are retained; gain figures show L.

![RMS envelopes](figures/v18/comp_envelopes.png)

![Transfer gain](figures/v18/comp_gain.png)

| Case | Stratum | Outer crest dB | Outer envelope corr C | Raw gain / target corr L | Clamped / target corr L | Smoothed / target corr L | High-clamped bins L |
|---|---|---:|---:|---:|---:|---:|---:|
'''
    for f in d['figures']:
        r=f['ratio_detail'][0];v=f['features']['outer']
        body+=f"| {f['sample_id']} | {f['category']} | {v['crest_db']:.4f} | {v['envelope_correlation_C']:.6f} | {r['target_gain_correlations']['raw']:.6f} | {r['target_gain_correlations']['clamped']:.6f} | {r['target_gain_correlations']['smoothed']:.6f} | {r['diagnostics']['fraction_ratio_high_clamped']:.4%} |\n"
    body+='''
The S/V magnitude ratio carries time-varying gain correction: its energy-weighted
gain follows the clean/input gain in the inspected cases. The three worst cases
share the already-selected high-alpha route, widths 9x9 and clamp 10. Clamping
removes large required gains; smoothing further reduces gain variation. For the
median cases, the original larger clamp leaves most correction intact. Thus the
retained evidence supports attenuation of dynamics correction as a mechanism,
without claiming an isolated causal effect of smoothing versus clamp or a universal
failure of fixed B1. Level changes and waveform blending also contribute; the
amplitude-sensitive metric intentionally counts them. PCM clipping can contribute
but is applied identically, so it is not a measurement-code repair.

## 3c — locked outcome

Keep every original score and the failed outer compression guard. No guard
recomputation, outer refit or selection rerun is justified. C*, if selected, is
exploratory; any later test pass must remain an exploratory pass. Test scores
have not been accessed for this audit. No GPU work was performed.

Evidence: `outputs/v16_20261108T162135Z/v18/comp-audit-v2/` (controls, mechanism,
ledger and execution receipts); unchanged `upstream_runtime.py`, upstream
`evaluate_control_multiple_degs_mass.py`, `target_guard.py`, `b1_selection_cv.py`,
`PREREG_v16_B1.md`, and `WS5_PROSPECTIVE_SELECTION.md`. The diagnostic NPY-hash
check failure and single corrected rerun are disclosed in OPERATIONAL_DEVIATIONS;
they did not alter the scientific measurement.
'''
    doc=Path('docs/v16/V18_COMP_GUARD_DIAGNOSIS.md');doc.write_text(body)
    (ROOT/'verdict.json').write_text(json.dumps(dict(utc=now(),verdict='NO_MEASUREMENT_BUG_FOUND_REAL_EFFECT',
        cstar_label='EXPLORATORY',measurement_code_changed=False,outer_guard=g,
        report=artifact(doc),evidence=[artifact(ROOT/(n+'.json')) for n in ('controls','mechanism','ledger')]),indent=2)+'\n')
    print(json.dumps(dict(status='GENERATED_PENDING_VISUAL_REVIEW',report=str(doc))))


if __name__=='__main__':main()
