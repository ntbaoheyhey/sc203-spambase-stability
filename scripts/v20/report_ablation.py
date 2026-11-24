"""Render reports from the sealed train-only analysis; never score or select."""
import argparse
import csv
import hashlib
import json
from pathlib import Path


MARKER = '\n<!-- v20c generated results -->\n'
METRICS = ('ssim', 'aligned_ssim', 'pq', 'kl_x1000', 'lsd', 'mr_stft', 'visqol')


def interval(v, percent=False):
    if v.get('mean') is None:
        return 'NA (' + v.get('status', 'not estimable') + ')'
    scale, suffix = (100, '%') if percent else (1, '')
    return f"{v['mean']*scale:.6f}{suffix} [{v['ci_low']*scale:.6f}, {v['ci_high']*scale:.6f}]"


def table(headers, rows):
    return '\n'.join(['| ' + ' | '.join(headers) + ' |',
        '| ' + ' | '.join(['---'] * len(headers)) + ' |'] +
        ['| ' + ' | '.join(map(str, r)) + ' |' for r in rows])


def figure(result, dest):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 1, figsize=(10, 7), sharey=True, layout='constrained')
    labels = {'R0':'Clean C', 'R1':'Framing / PCM16', 'R2':'Codec D(E(C))',
        'R3':'Empty-prompt generation', 'R4':'Unneeded correction',
        'R5':'Degraded X', 'R6':'Codec D(E(X))', 'R7':'Correct-prompt restoration'}
    for ax, rows in zip(axes, [('R0','R1','R2','R3','R4'), ('R5','R6','R7')]):
        for metric, offset, color, label in [('ssim',-.05,'#235b8e','Original metric'),
                ('aligned_ssim',.05,'#ba6233','Single-lag supplement')]:
            estimates = [result['row_table'][r][metric] for r in rows]
            means = [v['mean'] for v in estimates]
            ax.errorbar([i+offset for i in range(len(rows))], means,
                yerr=[[v['mean']-v['ci_low'] for v in estimates],
                      [v['ci_high']-v['mean'] for v in estimates]],
                marker='o', capsize=4, color=color, label=label)
        ax.set_xticks(range(len(rows)), [r+'\n'+labels[r] for r in rows], fontsize=9)
        ax.set_ylabel('Mel-SSIM vs clean C')
        ax.grid(axis='y', alpha=.25)
        ax.spines[['right','top']].set_visible(False)
    axes[0].legend(loc='best', fontsize=9)
    fig.suptitle(f"Train intervention chain: {len(result['sources'])} sources, 95% source-bootstrap CIs")
    fig.savefig(dest, metadata={'Date':None})
    plt.close(fig)


def reports(result, evidence, digest, figure_link):
    assert result['status']=='COMPLETE'
    assert result['scientific_label']=='TRAIN_ONLY_EXPLORATORY_CAUSAL_ABLATION'
    rows=result['row_table']
    intro=(f"Sealed result: `{evidence}`, SHA256 `{digest}`. "
        f"{len(result['sources'])} train sources; {result['records']} records; "
        f"{result['resamples']} paired source resamples, seed {result['seed']}. "
        "Rows average variants/seeds within source, then weight sources equally. "
        "All metric tables below use the pinned Kaggle CPU evaluator.\n")
    primary=table(['Row',*METRICS], [[r,*[interval(rows[r][m]) for m in METRICS]]
        for r in ('R0','R1','R2','R3','R4','R5','R6','R7')])
    hypotheses=table(['Hypothesis','Effect [95% CI]','Threshold','Holm adjusted p',
        'Effect threshold met','CI excludes zero','Supported','Extension band'],
        [[h,interval(v),v['threshold'],v['holm'].get('adjusted_p',v['holm'].get('p_adjusted')),
          v['effect_threshold_met'],v['ci_excludes_zero_in_expected_direction'],v['supported'],
          v['within_extension_band']] for h,v in result['hypotheses'].items()])
    share=table(['Component','Share [95% CI]'],
        [[name,interval(v,True)] for name,v in result['component_shares'].items()])
    latent=table(['Generated row','Distance','Estimate [95% CI]'],
        [[row,m,interval(v)] for row,metrics in result['latent_summary'].items() for m,v in metrics.items()])
    side=table(['Contrast','Mel-SSIM delta [95% CI]'],
        [[name,interval(v)] for name,v in result['side_contrasts'].items()])
    export=table(['Float minus PCM16','Metric','Delta [95% CI]'],
        [[row,m,interval(v)] for row,metrics in result['float_minus_pcm16'].items() for m,v in metrics.items()])
    codecs=table(['Codec/representation',*METRICS],
        [[r,*[interval(rows[r][m]) for m in METRICS]] for r in rows
         if r.startswith('codec:') or r in ('R2','R2-MS','R2-MS-GPU')])
    branch=result['decision_branch']
    decision=f"Decision branch: **{branch}**. M1 G2 authorized by this result: **{result['g2_allowed']}**."
    if branch=='GENERATION_SDEDIT_DESIGN_WAIT_USER':
        decision+=' Design only: initialize from partially noised E(X), vary the starting noise level on train data under a new preregistration, and retain the frozen decoder and evaluator. No implementation, tuning or G2 is started without user direction.'
    elif branch=='TIMING_WAIT_USER':
        decision+=' The lag intervention explains most of the measured R3 deficit. Earlier unaligned SSIM deficits therefore include a timing-sensitive metric component; they cannot be described entirely as spectral reconstruction loss. G2 waits for the user.'
    elif not result['g2_allowed']:
        decision+=' Complete the registered measurement diagnosis/extension where required; otherwise report and wait for the user before G2.'
    measurement=result['measurement_check']
    causal='\n\n'.join([intro, '### Recorded causal results', primary,
        f'![Intervention chain]({figure_link})', '### Hypotheses and decision', hypotheses, share, decision,
        'Train R6−R5: '+interval(measurement)+
        f"; discrepancy from the predeclared descriptive baseline pattern: {measurement['absolute_discrepancy']:.6f}. "
        f"Measurement diagnosis required: {measurement['requires_diagnosis']}. "
        f"Registered extension required: {result['extension_required']}.",
        '### Latents and side interventions', latent,
        result['latent_caveat']+'. No numerical closeness threshold was registered, so distances are reported without inventing a new pass/fail gate.',
        side, export,
        f"R7 original/rerender PCM16 mismatches: {len(result['r7_rerender_mismatches'])}; "
        f"export-only interpretation valid: {result['r7_float_export_contrast_interpretable']}. "
        'If mismatches exist, the float contrast includes rerender variation; original sealed S scores remain authoritative.',
        '### Descriptive codec comparison', codecs,
        'DAC channels are encoded independently; EnCodec uses the registered stereo bandwidth and resampling. '
        'R2 and primary R2-MS use CPU generation; R2-MS-GPU and public codecs use GPU generation. '
        'Evaluator metrics are CPU throughout. GenAE public weights were not verified; SAME-L uses the pinned public release. '
        'These reconstruction scores compare the tested codecs and do not prove a universal ceiling on all decoder outputs.',
        '### Metric validity', 'See METRIC_VALIDITY.md and the sealed analysis for all correlations and controlled-sensitivity results. '
        'Neither cross-metric agreement nor ViSQOL establishes perceived quality without listening evidence.'])+'\n'
    corr=result['correlations']
    correlation_table=table(['Metric','All records Spearman rho','Source/row means rho','Orientation'],
        [[m,corr['all_records'][m]['rho'],corr['source_row_means'][m]['rho'],result['metric_orientation'][m]]
         for m in ('visqol','lsd','mr_stft','pq')])
    sensitivity=table(['Controlled condition',*METRICS],
        [[r.removeprefix('sensitivity:'),*[interval(v[m]) for m in METRICS]]
         for r,v in result['sensitivity_deltas'].items()])
    validity='\n\n'.join([intro,'### Recorded validity results',correlation_table,
        'Correlations are descriptive; repeated records within source are dependent. '
        'Lower LSD/MR-STFT corresponds to better reconstruction, so their expected correlation sign is reversed. '
        'All 28 row-pair correlations, including paired differences, are in the sealed result and exported row-pairs.csv. '
        'NA denotes constant/insufficient values, with the reason retained in the result.',
        '### Controlled sensitivity',sensitivity,
        'Each entry is perturbation minus that source’s clean reference. Positive shifts are zero-padded. '
        'Loss after a small shift or gain is a sensitivity finding, not evidence of audible damage. '
        'The original Mel-SSIM remains official; lag correction is supplemental. '
        'ViSQOLAudio is a codec-oriented comparison metric with known limitations on generative audio. '
        'This study can diagnose sensitivity and cross-metric disagreement; it cannot validate Mel-SSIM as a human perceptual scale.'])+'\n'
    return causal,validity


def main():
    p=argparse.ArgumentParser();p.add_argument('result');p.add_argument('--docs',default='docs/v20')
    p.add_argument('--output',required=True);args=p.parse_args()
    path=Path(args.result);raw=path.read_bytes();result=json.loads(raw)
    output=Path(args.output);output.mkdir(parents=True,exist_ok=False)
    figure(result,output/'chain.svg')
    causal,validity=reports(result,str(path),hashlib.sha256(raw).hexdigest(),
        '../../'+str(output/'chain.svg'))
    for name,text in [('CAUSAL_ABLATION.md',causal),('METRIC_VALIDITY.md',validity)]:
        dest=Path(args.docs)/name
        prior=dest.read_text().split(MARKER)[0]
        dest.write_text(prior+MARKER+text)
    with (output/'row-pairs.csv').open('w') as f:
        writer=csv.writer(f);writer.writerow(['rows','metric','contrast','rho','n','reason'])
        for pair,metrics in result['correlations']['row_pairs'].items():
            for metric,contrasts in metrics.items():
                for contrast,v in contrasts.items():
                    writer.writerow([pair,metric,contrast,v['rho'],v['n'],v.get('reason','')])


if __name__=='__main__':main()
