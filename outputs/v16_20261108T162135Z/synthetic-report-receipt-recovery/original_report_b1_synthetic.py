"""Render the integrated generated-audio report; no scientific B1 claim."""
from common import *
import csv
import math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from b1_analysis_contract import BRANCHES, GROUPS, METRICS
from b1_decision_rules import evaluate_rules


def main():
    ctx=launch('b1-synthetic-report',__file__,parameters=dict(
        scope='generated_signal_pipeline_check',new_audio_scores=0,new_embeddings=0,
        no_scientific_verdict=True))
    dest=OUT/'b1-synthetic-report';dest.mkdir()
    source=OUT/'b1-fixed-file-controls-repair1/analysis.json'
    recovery=OUT/'b1-fixed-resume-audit/result.json'
    assert read(recovery)['status']=='PASS'
    report=read(source);assert report['scope']=='synthetic'
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        inputs=[artifact(source),artifact(recovery)],rules=artifact('scripts/v16/b1_decision_rules.py')))
    decisions=evaluate_rules(report,scope='synthetic')
    put(dest/'rule-outcomes.json',decisions)
    with (dest/'all_means.csv').open('x') as stream:
        writer=csv.DictWriter(stream,fieldnames=['group','metric','branch','n_samples','n_sources','mean','status'])
        writer.writeheader();writer.writerows(report['means'])
    with (dest/'all_contrasts.csv').open('x') as stream:
        fields=['group','metric','method','comparator','n_samples','n_sources','status',
            'delta_method_minus_comparator','ci_low','ci_high','raw_p','holm_p','holm_family_size']
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
        for row in report['contrasts']:
            record={k:row.get(k) for k in fields}
            record.update(raw_p=row['holm']['raw_p'],holm_p=row['holm']['adjusted_p'],holm_family_size=row['holm']['family_size'])
            writer.writerow(record)
    table={(r['group'],r['metric'],r['branch']):r for r in report['means']}
    labels={'input':'Input X','vae':'VAE-like V','sonicmaster':'Restoration-like S',
        'blend_0p5':'Blend 0.5','blend_alpha_0p1':'Blend 0.1','vrg_residual_0p25':'Residual 0.25',
        'vrg_residual_1':'Residual 1','B1-0':'B1-0','B1-C':'B1-C'}
    colors=['#48566a','#8a949f','#1b8a8c','#a977b0','#8764a4','#bd7f2d','#bc5c29','#1368bc','#be2e4f']
    markers=['o','s','D','v','^','<','>','P','X']
    points=[(table['All','ssim',b]['mean'],table['All','pq',b]['mean']) for b in BRANCHES]
    frontier=[i for i,(x,y) in enumerate(points) if not any(xx>=x and yy>=y and (xx>x or yy>y) for xx,yy in points)]
    fig,ax=plt.subplots(figsize=(10,5.6));fig.subplots_adjust(right=.70,bottom=.19,top=.80)
    for i,(b,(x,y),color,marker) in enumerate(zip(BRANCHES,points,colors,markers)):
        ax.scatter(x,y,c=color,marker=marker,s=75,label=labels[b],edgecolors='white',linewidths=.6,zorder=3)
    if len(frontier)>1:
        sorted_frontier=sorted(points[i] for i in frontier)
        ax.plot([p[0] for p in sorted_frontier],[p[1] for p in sorted_frontier],color='#77828a',linestyle=':',linewidth=1.2)
    ax.set_xlabel('Rendered-audio mel-SSIM (higher is better)')
    ax.set_ylabel('Audiobox PQ (higher is better)')
    ax.grid(alpha=.2);ax.margins(.1)
    ax.legend(loc='center left',bbox_to_anchor=(1.02,.5),frameon=False,fontsize=10)
    fig.suptitle('SYNTHETIC SIGNALS — PIPELINE CHECK',fontsize=16,fontweight='bold',y=.96)
    fig.text(.125,.865,'Two generated sources; nine fixed branches; actual PCM exports and metric calls.',fontsize=10)
    fig.text(.125,.07,'No SonicMasterDataset audio or model outputs. These points are not method evidence.\nDotted line: descriptive dominance among fixture means; no method selection or significance claim.',fontsize=9,color='#4b5563')
    fig.savefig(dest/'synthetic_pareto.png',dpi=160);plt.close(fig)
    lines=['# Synthetic pipeline report — not a B1 experiment','',
        'Two generated short stereo signals validate the complete execution/reporting path. X/V/S/C here are constructed waveforms, not SonicMaster outputs or dataset references. No scientific method verdict follows.','',
        'Every exported branch was scored from PCM16. The complete machine-readable tables retain all23groups, all19target attributes, missing groups and all4600Holm slots. The small fixture cannot support conclusions about real degradation types.','',
        '![Synthetic reporting check](synthetic_pareto.png)','',
        '| Branch | mel-SSIM | PQ | KL×1000 | MR-STFT | LSD |','|---|---:|---:|---:|---:|---:|']
    for b in BRANCHES:
        values=[table['All',m,b]['mean'] for m in ('ssim','pq','kl_x1000','mr_stft','lsd')]
        lines.append('| '+labels[b]+' | '+' | '.join(f'{v:.6f}' for v in values)+' |')
    lines+=['','## Rule-code output on this fixture','',
        'All outcomes below are software checks. Source-bootstrap intervals use only two invented sources and are not benchmark evidence. The official entry point remains closed.','',
        '| Group | Fixture B1-0 rule state | Fixture B1-C rule state | Samples / sources |',
        '|---|---|---|---|']
    for g in GROUPS:
        rows=[next(r for r in decisions['groups'] if r['group']==g and r['method']==b) for b in ('B1-0','B1-C')]
        lines.append(f"| {g} | {rows[0]['status']} | {rows[1]['status']} | {rows[0]['n_samples']} / {rows[0]['n_sources']} |")
    lines+=['','## Interpretation and provenance','',
        'The figure is a reporting fixture. No curve fitting, tuning, branch choice or test scoring was performed. Neither this plot nor the fixture rule states clear the real alignment/parity gates. The baseline report and D1 package remain unchanged.','',
        'See `B1_FIXED_FILE_EXECUTION.md` and `B1_DECISION_RULE_IMPLEMENTATION.md` for executed-call provenance, retained failures and rule interpretation. Full means/contrasts are in `all_means.csv` and `all_contrasts.csv`; guard and FAD source intervals remain in the pinned input analysis and `rule-outcomes.json`.']
    (dest/'REPORT.md').write_text('\n'.join(lines)+'\n')
    checks=dict(means=len(report['means'])==len(GROUPS)*len(METRICS)*(len(BRANCHES)+1),
        contrasts=len(report['contrasts'])==4600,all_23_groups_in_report=all('| '+g+' |' in '\n'.join(lines) for g in GROUPS),
        nine_plot_points=len(points)==9,finite_points=all(math.isfinite(v) for p in points for v in p),
        scientific_verdict_absent=decisions['scientific_verdict'] is None)
    result=dict(utc=now(),status='STRUCTURAL_PASS_PENDING_VISUAL_QA' if all(checks.values()) else 'FAIL',
        checks=checks,means=len(report['means']),contrasts=len(report['contrasts']),
        new_audio_scores=0,new_embeddings=0,new_gpu_hours=0,scope='synthetic_only')
    put(dest/'result.json',result)
    record(ctx,'v16_b1_synthetic_report',list(sorted(p for p in dest.iterdir() if p.is_file())),
        status=result['status'],split='generated_synthetic_audio')
    print(json.dumps(result))


if __name__=='__main__':main()
