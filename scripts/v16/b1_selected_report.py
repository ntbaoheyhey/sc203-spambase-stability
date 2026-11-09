# Selected-analysis adapter; fixed campaign sources remain immutable.
"""Export complete registered tables; fixture reports retain conspicuous labels."""
import csv
import json
import math
from pathlib import Path

from common import artifact, stop


def export_report(directory, report, decisions, tables):
    from b1_selected_contract import BRANCHES, GROUPS, METHODS, members, index_scores
    from b1_selected_rules import evaluate_rules
    from b1_statistics import paired_summary
    scope = report['scope']
    if scope == 'official_test':
        from b1_authorized_protocol import require_execution_gates
        require_execution_gates()
    if scope not in ('synthetic', 'official_test') or tables['scope'] != scope or decisions['scope'] != scope:
        raise ValueError('Report, decisions and input table scopes must agree')
    if decisions != evaluate_rules(report, scope=scope):
        raise ValueError('Rule outcomes do not match complete analysis')
    rows = tables['manifest']
    if report['samples'] != len(rows) or report['sources'] != len({r['source_id'] for r in rows}):
        raise ValueError('Analysis and collected sample counts differ')
    scores = index_scores(rows, tables['scores'])
    for cell in report['means']:
        if cell['metric'] == 'fad_clap' or cell['branch'] == 'oracle_upper_bound':
            continue
        subset = members(rows, cell['group'], cell['metric'])
        expected = math.fsum(scores[r['sample_id'], cell['branch'], cell['metric']] for r in subset)/len(subset) if subset else None
        if cell['mean'] != expected or cell['n_samples'] != len(subset):
            raise ValueError('Analysis mean differs from collected values')
    dest = Path(directory)
    dest.mkdir()  # Never silently replace a previous report.
    def table(name, records, fields):
        with (dest / name).open('x', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=fields, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(records)
    table('all_means.csv', report['means'], ['group', 'metric', 'branch', 'n_samples', 'n_sources', 'mean', 'status'])
    table('all_contrasts.csv', [dict(r, raw_p=r['holm']['raw_p'], holm_p=r['holm']['adjusted_p'],
        holm_family_size=r['holm']['family_size'], holm_reject=r['holm']['reject_at_0p05']) for r in report['contrasts']],
        ['group', 'metric', 'method', 'comparator', 'n_samples', 'n_sources', 'status',
         'delta_method_minus_comparator', 'ci_low', 'ci_high', 'raw_p', 'holm_p', 'holm_family_size', 'holm_reject'])
    table('target_guard.csv', [dict(group=g['group'], branch=b, **a,
        mean_normalized_worsening=v['average_normalized_deterioration'])
        for g in report['guard_groups'] for b,v in g['branches'].items() for a in v['attributes']],
        ['group', 'branch', 'attribute', 'n', 'sources', 'included', 'normalized_deterioration', 'mean_normalized_worsening'])
    table('seven_criteria.csv', [dict(method=r['method'], group=r['group'], n_samples=r['n_samples'],
        n_sources=r['n_sources'], overall=r['status'], criterion=k, status=v['status'],
        evidence=json.dumps(v['evidence'], sort_keys=True, allow_nan=False))
        for r in decisions['groups'] for k,v in r['criteria'].items()],
        ['method', 'group', 'n_samples', 'n_sources', 'overall', 'criterion', 'status', 'evidence'])
    budget=[]
    for group in GROUPS:
        stop()
        subset=members(rows,group,'ssim')
        for name, a, b in [('codec_X_to_V','vae','input'), ('restoration_V_to_S','sonicmaster','vae'),
                           ('recovered_B1_0_vs_S','B1-0','sonicmaster'), ('recovered_B1_C_vs_S','B1-C','sonicmaster'), ('recovered_selected_vs_S','B1-selected','sonicmaster')]:
            item=dict(group=group,component=name,method=a,comparator=b,n_samples=0,n_sources=0,
                delta_method_minus_comparator=None,ci_low=None,ci_high=None,status='NO_REGISTERED_SAMPLES')
            if subset:
                ids=[r['sample_id'] for r in subset]
                item.update(paired_summary(ids,[r['source_id'] for r in subset],
                    [scores[sid,a,'ssim'] for sid in ids],[scores[sid,b,'ssim'] for sid in ids],True),status='COMPUTED')
            budget.append(item)
    table('fidelity_budget.csv',budget,['group','component','method','comparator','n_samples','n_sources',
        'delta_method_minus_comparator','ci_low','ci_high','status'])
    with (dest/'fidelity_budget.json').open('x') as stream:
        json.dump(budget,stream,indent=2,allow_nan=False)
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    means={(r['group'],r['metric'],r['branch']):r for r in report['means']}
    fig=Figure(figsize=(10,6));FigureCanvasAgg(fig)
    ax=fig.add_subplot(111);fig.subplots_adjust(right=.72,bottom=.18,top=.80)
    pts=[]
    for i,b in enumerate((*BRANCHES,'oracle_upper_bound')):
        x,y=[means['All',m,b]['mean'] for m in ('ssim','pq')]
        if not all(isinstance(v,(int,float)) and math.isfinite(v) for v in (x,y)):
            raise ValueError('Finite All Pareto coordinates required')
        ax.scatter(x,y,s=90 if b in METHODS else 60,marker='*' if b=='oracle_upper_bound' else
            ('X' if b in METHODS else 'o'),label=b,zorder=3)
        if b!='oracle_upper_bound':pts.append((x,y))
    frontier=sorted(p for p in pts if not any(q[0]>=p[0] and q[1]>=p[1] and q!=p for q in pts))
    if len(frontier)>1:ax.plot(*zip(*frontier),linestyle=':',color='#777777',linewidth=1)
    ax.set(xlabel='mel-SSIM (higher is better)',ylabel='Audiobox PQ (higher is better)')
    ax.grid(alpha=.2);ax.margins(.12)
    ax.legend(loc='center left',bbox_to_anchor=(1.02,.5),frameon=False,fontsize=9)
    title='SYNTHETIC FIXTURE — NOT METHOD EVIDENCE' if scope=='synthetic' else 'Frozen selected B1 experiment — all registered samples'
    fig.suptitle(title,fontsize=14,fontweight='bold',y=.95)
    fig.text(.125,.845,f"{report['samples']} samples / {report['sources']} sources; validation-selected configuration; fixed comparators.",fontsize=10)
    fig.text(.125,.06,'Dots are point estimates; source-bootstrap intervals and Holm values are in the tables.\nOracle is an upper bound, excluded from the dotted descriptive frontier.',fontsize=9)
    fig.savefig(dest/'pareto.png',dpi=160)
    def fmt(v):return 'NA' if v is None else f'{v:.6f}'
    lines=['# '+title,'',
        'Generated-signal software check only. No scientific method verdict.' if scope=='synthetic' else
        'One validation-selected configuration on official test. Every comparator and registered breakdown is shown; no test-dependent selection.','',
        f"Samples: {report['samples']}; sources: {report['sources']}. Source bootstrap: 1,000 resamples, seed 20261108. All 2,300 selected-family Holm slots remain reserved. The separate original 4,600-slot fixed family is unchanged; no joint-family error-rate claim. Locked criteria 1/4 use percentile CIs; they are not simultaneous intervals.",'',
        '![Fidelity versus PQ](pareto.png)','',
        'The machine-readable files contain every registered mean, contrast, guard and criterion. FAD/guard intervals are descriptive and not population-bias corrections. Target guard uses frozen official-validation input-error normalizers; missing normalizers remain unresolved; clipping is included after its canonical-evaluator audit.','']
    for group in GROUPS:
        lines += ['## '+group,'','| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |',
                  '|---|---:|---:|---:|---:|---:|---:|']
        for b in (*BRANCHES,'oracle_upper_bound'):
            lines.append('| '+b+' | '+' | '.join(fmt(means[group,m,b]['mean']) for m in
                ('ssim','pq','kl_x1000','fad_clap','mr_stft','lsd'))+' |')
        lines += ['','| Method | Overall | '+ ' | '.join('C'+str(i) for i in range(1,8))+' |',
                  '|---|---|'+ '|'.join(['---']*7)+'|']
        for method in METHODS:
            row=next(r for r in decisions['groups'] if r['group']==group and r['method']==method)
            lines.append('| '+method+' | '+row['status']+' | '+
                ' | '.join(row['criteria'][str(i)]['status'] for i in range(1,8))+' |')
        lines += ['','Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.','']
    lines += ['## Fidelity budget','',
        'The budget is an arithmetic decomposition, not a causal proof: codec X→V; restoration V→S; recovery B1−S. Every group and its source-cluster interval is retained in fidelity_budget.csv.','',
        'All empirical results are conditional on the collected evaluator, common support and protocol. A passing implementation check is not a method result.']
    (dest/'REPORT.md').write_text('\n'.join(lines)+'\n')
    return [artifact(p) for p in sorted(dest.iterdir()) if p.is_file()]
