"""Report completed fixed/selected results without recalculating statistics."""
import argparse
import json
from pathlib import Path
import shutil
from common import OUT, artifact, now, read
from metadata import fresh

DOCS=Path('docs/v16')
LABELS={'fixed':'CONFIRMATORY fixed B1','selected':'EXPLORATORY C*'}


def fmt(v):
    return 'NA' if v is None else f'{v:.6f}'


def delta(r):
    return f"{fmt(r.get('delta_method_minus_comparator'))} [{fmt(r.get('ci_low'))}, {fmt(r.get('ci_high'))}]"


def build(kind):
    dest=OUT/('b1-official-analysis/attempts/0002' if kind=='fixed' else 'b1-selected-analysis/attempts/0000')
    result=read(dest/'result.json')
    assert result['status']=='COMPLETE_PENDING_VISUAL_QA'
    analysis=read(dest/'analysis.json');decisions=read(dest/'decisions.json')
    for pin in [result['analysis'],result['decisions'],*result['exports']]:
        assert artifact(pin['path'])==pin
    groups=[r['group'] for r in analysis['fad_groups']]
    assert len(groups)==len(set(groups))==23
    methods=['B1-0','B1-C'] if kind=='fixed' else ['B1-selected']
    c={r['contrast_id']:r for r in analysis['contrasts']}
    m={(r['group'],r['metric'],r['branch']):r['mean'] for r in analysis['means']}
    d={(r['group'],r['method']):r for r in decisions['groups']}
    nslots=4600 if kind=='fixed' else 2300
    assert analysis['family_size']==len(c)==nslots
    assert len(d)==23*len(methods)
    figdir=DOCS/'figures/v19';figdir.mkdir(exist_ok=True)
    if kind == 'selected':
        from figures import render
        delivery_figures = render(analysis, figdir)
    else:
        shutil.copyfile(dest/'report/pareto.png',figdir/(kind+'-pareto.png'))
        delivery_figures = [figdir/(kind+'-pareto.png')]
    label=LABELS[kind]
    lines=['# '+label+' — official-test report','',f'Generated {now()} from complete durable result files. No statistic or metric was recalculated by this report generator.','',
        '1400 samples / 200 sources; all 23 registered groups; 1000 source-cluster resamples, seed 20261108. '+
        f'All {nslots} Holm slots retained. Criteria 1/4 use the locked percentile CIs, not simultaneous intervals. FAD/guard CIs are descriptive.','',
        'The approved KL/PQ/lag amendment remains active. Original external parity failures and lag flags remain disclosed; no alignment, threshold, score or route changed.','',
        f'![{label} Pareto](figures/v19/{kind}-pareto.png)','',
        '| Method | All verdict | C1 | C2 | C3 | C4 | C5 | C6 | C7 |',
        '|---|---|---|---|---|---|---|---|---|']
    for method in methods:
        row=d['All',method]
        lines.append('| '+method+' | '+row['status']+' | '+' | '.join(row['criteria'][str(i)]['status'] for i in range(1,8))+' |')
    lines += ['', 'C1: SSIM improvement CI versus S; C2: PQ delta >= -0.10; C3: KL <= 1.05×S; C4: one CI-supported fidelity metric beats both X and blend 0.5; C5: complete group reporting; C6: mean/per-attribute target guard; C7: SSIM/guard point dominance over residual lambda=1.','']
    if kind=='selected':
        lines += ['C* remains **EXPLORATORY**, including every table and figure in this report. A complete seven-criterion pass could only be an exploratory pass. Unresolved guards remain unresolved. Selection was frozen before access to fixed-B1 results.','',
            '![EXPLORATORY C* source-cluster intervals](figures/v19/selected-group-intervals.png)','',
            'The original v16 exporter artifacts are retained byte-for-byte as evidence; their generic selected-test titles do not imply confirmatory status. All v19 delivery figures explicitly carry EXPLORATORY.','']
    for method in methods:
        types=[c['|'.join((g,'ssim',method,'sonicmaster'))] for g in groups if g.startswith('attribute:')]
        order=sorted(types,key=lambda r:r['delta_method_minus_comparator'])
        lines += [f"Descriptive SSIM extremes for {method}: strongest {order[-1]['group']} {delta(order[-1])}; weakest {order[0]['group']} {delta(order[0])}. This ranking does not choose a method or route.",'']
    lines += ['## Every group and all seven criteria','',
        '| Group | Method | N/source | ΔSSIM vs S [95% CI] | ΔPQ vs S [95% CI] | KL / S KL | Mean guard | C1–C7 |',
        '|---|---|---:|---|---|---|---|---|']
    for group in groups:
        for method in methods:
            row=d[group,method]
            lines.append('| '+group+' | '+method+f" | {row['n_samples']}/{row['n_sources']} | "+
                delta(c['|'.join((group,'ssim',method,'sonicmaster'))])+' | '+
                delta(c['|'.join((group,'pq',method,'sonicmaster'))])+f" | {fmt(m[group,'kl_x1000',method])} / {fmt(m[group,'kl_x1000','sonicmaster'])} | "+
                fmt(row['criteria']['6']['evidence'].get('average'))+' | '+
                '/'.join(row['criteria'][str(i)]['status'] for i in range(1,8))+' |')
    lines += ['', '## Residual lambda=1 and blend 0.5','',
        '| Group | Method | ΔSSIM vs residual [95% CI] | Δguard vs residual [95% CI] | ΔSSIM vs blend [95% CI] |',
        '|---|---|---|---|---|']
    for group in groups:
        for method in methods:
            ev=d[group,method]['criteria']['7']['evidence'];ci=ev['guard_ci'] or [None,None]
            lines.append('| '+group+' | '+method+' | '+delta(c['|'.join((group,'ssim',method,'vrg_residual_1'))])+
                f" | {fmt(ev['guard_delta'])} [{fmt(ci[0])}, {fmt(ci[1])}] | "+delta(c['|'.join((group,'ssim',method,'blend_0p5'))])+' |')
    lines += ['', '## Compression error next to level (descriptive only)','',
        'Mean frame RMS uses unpadded 2048-sample mono-mean windows, hop 1024. C denotes the clean reference. RMS averages all samples in each group; compression absolute error averages the comp-labelled subset. Linear-frame RMS standard deviation is level-sensitive by definition. This note changes no criterion.','']
    rms=read(OUT/'v19/rms-fixed/result.json')
    rms_rows={r['group']:r for r in rms['groups']}
    if kind=='selected':
        for row in read(OUT/'v19/rms-selected/result.json')['groups']:
            rms_rows[row['group']]['branches'].update(row['branches'])
    names=['X','V','S','B1-0','B1-C','C']+(['C*'] if kind=='selected' else [])
    lines += ['| Group | N / comp N | '+' | '.join(n+' RMS / comp error' for n in names)+' |',
        '|---|---:|'+'---|'*len(names)]
    for group in groups:
        row=rms_rows[group]
        lines.append('| '+group+f" | {row['n_samples']} / {row['comp_samples']} | "+' | '.join(
            fmt(row['branches'][n]['mean_frame_rms'])+' / '+fmt(row['branches'][n]['compression_absolute_error']) for n in names)+' |')
    if kind=='selected':
        rms_start = lines.index('## Compression error next to level (descriptive only)')
        rms_note = ['# v19 descriptive RMS level note', '',
            'Fixed B1-0/B1-C: confirmatory verdict unavailable after the S2 stop. C*: EXPLORATORY. All values below are descriptive and cannot replace any criterion.', ''] + lines[rms_start:]
        rms_note += ['', 'Evidence: outputs/v16_20261108T162135Z/v19/rms-fixed/result.json and v19/rms-selected/result.json. Original audio hashes and sample values are retained in those directories.']
        (DOCS/'RMS_LEVEL_NOTE_v19.md').write_text('\n'.join(rms_note)+'\n')
        guard = next(r for r in analysis['guard_groups'] if r['group']=='All')['branches']['B1-selected']
        lines += ['', '## Complete target guard — EXPLORATORY', '',
            'Frozen validation denominators only. The mean limit is 0.02; each eligible attribute limit is 0.05 (at least 10 samples and 5 sources). Raw errors are retained even when the denominator is absent. This table does not resolve an unknown overall guard.', '',
            '| Attribute | N / sources | C* raw error | S raw error | Frozen denominator | Normalized worsening | Normalization |',
            '|---|---:|---:|---:|---:|---:|---|']
        for r in guard['attributes']:
            lines.append('| '+r['attribute']+f" | {r['n']} / {r['sources']} | "+
                ' | '.join(fmt(r[k]) for k in ('candidate_mean_error','baseline_mean_error','denominator','normalized_deterioration'))+
                ' | '+r['normalization_status']+' |')
        absent=['small','big','mix','real','volume','stereo','clip']
        manifest=read(dest.parent.parent/'tables.json')['manifest']
        absent_union=[r for r in manifest if set(r['attributes']) & set(absent)]
        lines += ['', '## Validation-absent stratum — EXPLORATORY','',
            'These seven labels had no frozen validation denominator. Each normalized guard remains NA; no test denominator is substituted. Raw errors below use all test samples carrying the named label (overlapping label strata).','',
            f"The union carrying at least one validation-absent label contains {len(absent_union)} unique test samples / {len({r['source_id'] for r in absent_union})} sources. Different raw attribute units are not pooled into one error. No extra inferential group or Holm slot is added.", '',
            '| Label | N / sources | C* raw absolute error | S raw absolute error | Normalized guard |',
            '|---|---:|---:|---:|---|']
        for attr in absent:
            group='attribute:'+attr;row=d[group,'B1-selected']
            lines.append(f"| {attr} | {row['n_samples']}/{row['n_sources']} | {fmt(m[group,attr,'B1-selected'])} | {fmt(m[group,attr,'sonicmaster'])} | NA — no frozen denominator |")
        if read(OUT/'v19/part-a-result.json')['status']=='COMPLETE':
            lines += ['', '## Descriptive C* / fixed B1-0 / S — EXPLORATORY','',
                'No comparison in this table selects or changes anything.','',
                '| Group | C* SSIM / PQ / KL×1000 | fixed B1-0 SSIM / PQ / KL×1000 | S SSIM / PQ / KL×1000 |',
                '|---|---|---|---|']
            for group in groups:
                lines.append('| '+group+' | '+' | '.join(' / '.join(fmt(m[group,metric,b]) for metric in ('ssim','pq','kl_x1000')) for b in ('B1-selected','B1-0','sonicmaster'))+' |')
        else:
            lines += ['', 'The optional C* / fixed B1-0 / S comparison is omitted because Part A produced no fixed-B1 analysis result.']
    lines += ['', '## Complete result files','',f'Artifacts are under `{dest}/report/`: all_means.csv, all_contrasts.csv (raw p, Holm p, all CIs), target_guard.csv, seven_criteria.csv (full evidence per criterion), fidelity_budget.json and the original REPORT.md. No registered type is omitted. The signed guard and every supported attribute remain visible in analysis.json and decisions.json.','',
        f"Evidence SHA256: analysis `{result['analysis']['sha256']}`; decisions `{result['decisions']['sha256']}`."]
    target=DOCS/('B1_TEST_REPORT.md' if kind=='fixed' else 'CSTAR_TEST_REPORT_v19.md')
    target.write_text('\n'.join(lines)+'\n')
    if kind=='fixed':
        budget=read(dest/'report/fidelity_budget.json')
        b={(r['group'],r['component']):r for r in budget}
        old=(DOCS/'FIDELITY_BUDGET.md').read_text().splitlines()
        updated=[]
        for line in old:
            if line.startswith('B1 recovery is NOT EVALUABLE:'):
                line='B1 recovery below comes from the complete v19 common-support fixed-test result. The original X/V/S columns retain their original run1400 support; they must not be algebraically mixed with the newly reported common-support B1−S deltas. Original external parity and lag failures remain disclosed under the approved amendment.'
            if line.startswith('| ') and not line.startswith('| Group '):
                cells=line.split('|');group=cells[1].strip().replace('type:','attribute:')
                if (group,'recovered_B1_0_vs_S') in b:
                    cells[-2]=' B1-0 '+delta(b[group,'recovered_B1_0_vs_S'])+'; B1-C '+delta(b[group,'recovered_B1_C_vs_S'])+' '
                    line='|'.join(cells)
            updated.append(line)
        updated += ['', f'v19 B1 recovery evidence: `{dest}/report/fidelity_budget.json`. The complete common-support decomposition is retained in that file.']
        (DOCS/'FIDELITY_BUDGET.md').write_text('\n'.join(updated)+'\n')
    receipt=OUT/('v19/'+kind+'-report-generated.json')
    fresh(receipt,dict(utc=now(),status='COMPLETE_PENDING_VISUAL_QA',scientific_label=label,
        groups=23,criteria_cells=23*len(methods)*7,holm_slots=nslots,report=artifact(target),
        source_result=artifact(dest/'result.json'),figure=artifact(figdir/(kind+'-pareto.png')),
        delivery_figures=[artifact(p) for p in delivery_figures],
        source=artifact(__file__),metric_calls=0))
    print(json.dumps(dict(report=str(target),groups=23,verdict=decisions['scientific_verdict'])))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('kind',choices=['fixed','selected'])
    build(parser.parse_args().kind)
