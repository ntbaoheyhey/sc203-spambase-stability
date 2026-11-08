"""Report existing diagnostic draws without further embedding or audio scoring."""
from common import *
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import NullLocator, NullFormatter


def main():
    ctx=launch('report-fad-coupling-v2',__file__,parameters=dict(new_audio_scores=0,new_embeddings=0,
        fit_cutoffs_sources=[14,29,57,100],interpretation='descriptive_finite_pool_sensitivity_only'))
    dest=OUT/'fad-reference-coupling-report-v2';dest.mkdir()
    source=OUT/'fad-reference-coupling';r=read(source/'result.json');frame=pd.read_csv(source/'comparison.csv')
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        inputs=[artifact(source/'result.json'),artifact(source/'comparison.csv')]))
    fit_rows=[]
    for branch in ['input','vae','sonicmaster']:
        for cutoff in ctx['parameters']['fit_cutoffs_sources']:
            data=frame[(frame.branch==branch)&(frame.n_sources>=cutoff)]
            for design,column in [('paired','paired_fad'),('independent_reference','independent_reference_fad')]:
                slope,intercept=np.polyfit(1/data.n_samples,data[column],1)
                fit_rows.append(dict(branch=branch,min_sources=cutoff,design=design,
                    sample_sizes=int(data.n_sources.nunique()),slope=float(slope),intercept=float(intercept)))
    put(dest/'fit_sensitivity.json',fit_rows)
    fig,axes=plt.subplots(1,3,figsize=(12,3.8),sharex=True)
    for ax,branch in zip(axes,['input','vae','sonicmaster']):
        data=frame[frame.branch==branch]
        for design,column,color in [('Paired reference','paired_fad','#166088'),('Independent reference','independent_reference_fad','#c65b1b')]:
            ax.scatter(data.n_sources,data[column],s=12,alpha=.25,color=color)
            grouped=data.groupby('n_sources')[column].mean()
            ax.plot(grouped.index,grouped.values,'o-',ms=4,color=color,label=design)
        ax.set_title({'input':'Input','vae':'VAE roundtrip','sonicmaster':'SonicMaster'}[branch])
        ax.set_xscale('log');ax.xaxis.set_minor_locator(NullLocator());ax.xaxis.set_minor_formatter(NullFormatter());ax.set_xticks([14,29,57,100,200],[14,29,57,100,200]);ax.grid(alpha=.2)
        ax.set_xlabel('Sources (7 variants each)');ax.set_ylabel('FAD-CLAP')
    axes[0].legend(fontsize=8)
    fig.suptitle('Finite-pool reference sensitivity: 200 sources, cached baseline embeddings',fontsize=11)
    fig.tight_layout();fig.savefig(dest/'fad_reference_sensitivity.png',dpi=160);plt.close(fig)
    lines=['# FAD reference pairing and extrapolation sensitivity','',
        'This follow-up uses only the original run1400 CLAP embeddings. No audio metric, CLAP inference or new method score is computed. Original reported FAD values and the earlier paired-source analysis remain unchanged.','',
        'For each of the earlier 30 candidate-source subsets, retain exactly the same processed audio embeddings and choose a clean reference subset independently from the same finite pool of 200 sources. Both sides contain all seven variants/repetitions per source. Five fixed seeds are used at each size. Independent subsets can overlap; this is not an external reference population. All 15 full-pool branch/seed checks reproduce the original FAD within 1e-6.','',
        '| SonicMaster sources / samples | Paired reference FAD | Independent reference FAD | Clean-to-clean composition FAD |',
        '|---|---:|---:|---:|']
    for x in r['sizes']:
        if x['branch']=='sonicmaster':
            lines.append(f'| {x["n_sources"]} / {x["n_samples"]} | {x["paired_mean"]:.6f} | {x["independent_mean"]:.6f} | {x["clean_composition_mean"]:.6g} |')
    lines+=['','The clean-to-clean column measures composition mismatch between the two chosen reference source sets, not restoration error. Its full-pool value of about -8.66e-8 is eigendecomposition roundoff around zero and is retained without clipping. Independent reference sampling raises the small-subset FAD here. Pairing therefore affects the size curve, but changing reference draws does not remove the paper gap: at the full pool both designs remain SonicMaster FAD 0.109114, versus the received paper value 0.073.','',
        '| Branch | Paired 1/n intercept | Independent-reference 1/n intercept |','|---|---:|---:|']
    for x in r['fits']:lines.append(f'| {x["branch"]} | {x["paired"]["intercept"]:.6f} | {x["independent_reference"]["intercept"]:.6f} |')
    lines+=['','The all-size independent-reference SonicMaster intercept is 0.115714, still above the finite-pool point. A positive 1/n slope is compatible with finite-sample bias, but a fitted intercept above the actual largest-sample value also exposes model-fit limitations. It is not a corrected population score.','',
        'A post-analysis fit-range sensitivity check retains every listed lower cutoff rather than selecting a favorable extrapolation. These fits reuse the same data and are descriptive, not independent tests.','',
        '| Minimum sources in fit | Distinct sizes | SonicMaster paired intercept | Independent-reference intercept |',
        '|---|---:|---:|---:|']
    for cutoff in ctx['parameters']['fit_cutoffs_sources']:
        a=next(x for x in fit_rows if x['branch']=='sonicmaster' and x['min_sources']==cutoff and x['design']=='paired')
        b=next(x for x in fit_rows if x['branch']=='sonicmaster' and x['min_sources']==cutoff and x['design']=='independent_reference')
        lines.append(f'| {cutoff} | {a["sample_sizes"]} | {a["intercept"]:.6f} | {b["intercept"]:.6f} |')
    lines+=['','Five-seed ranges are not confidence intervals. Subsets overlap; repeated clean embeddings, covariance rank and only 200 source identities limit population inference. This control identifies reference-composition sensitivity without attributing the whole paper gap to it. It provides no basis to replace the original FAD values or relax any B1 success criterion.','',
        f'Figure: `{dest}/fad_reference_sensitivity.png`. Raw draws/subset identities: `{source}/comparison.csv` and `source_subsets.json`. All branch/cutoff fits: `{dest}/fit_sensitivity.json`.']
    (DOCS/'FAD_REFERENCE_COUPLING.md').write_text('\n'.join(lines)+'\n')
    result=dict(utc=now(),status='GENERATED_PENDING_VISUAL_QA',new_audio_scores=0,new_embeddings=0,
        fit_rows=len(fit_rows),artifacts=[artifact(DOCS/'FAD_REFERENCE_COUPLING.md'),artifact(dest/'fit_sensitivity.json'),artifact(dest/'fad_reference_sensitivity.png')])
    put(dest/'result.json',result)
    record(ctx,'v16_report_fad_coupling_v2',[dest/'intent.json',dest/'result.json',DOCS/'FAD_REFERENCE_COUPLING.md',dest/'fit_sensitivity.json',dest/'fad_reference_sensitivity.png'],status=result['status'])
    print(json.dumps({k:v for k,v in result.items() if k!='artifacts'}))


if __name__=='__main__':main()
