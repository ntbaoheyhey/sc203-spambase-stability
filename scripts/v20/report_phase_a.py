"""Render reports from sealed S2-lite results; no statistical recomputation."""
import hashlib
import json
from pathlib import Path

BASE = Path('outputs/v16_20261108T162135Z/v20c/s2-lite')
def read(p): return json.loads(Path(p).read_text())
def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def delta(c):
    return f"{c['delta_method_minus_comparator']:+.6f} [{c['ci_low']:+.6f}, {c['ci_high']:+.6f}]"
def contrast(g, method, metric, comparator='sonicmaster'):
    return next(c for c in g['contrasts'] if (c['method'],c['metric'],c['comparator'])==(method,metric,comparator))
def main():
    receipt=read(BASE/'result.json'); assert receipt['status']=='COMPLETE'
    for key in ('fixed','selected'):
        pin=receipt[key]; assert digest(pin['path'])==pin['sha256']
    fixed,selected=(read(receipt[k]['path']) for k in ('fixed','selected'))
    assert fixed['family_size']==4600 and selected['family_size']==2300
    assert fixed['metric_calls']==selected['metric_calls']==0
    for folder,result in [('fixed',fixed),('selected',selected)]:
        assert len(result['groups'])==23 and result['samples']==1400 and result['sources']==200
        for g in result['groups']:
            p=BASE/folder/(g['group'].replace(':','-')+'.json')
            assert read(p.with_suffix('.complete.json'))['result']['sha256']==digest(p)
    methods=('B1-0','B1-C')
    lines=['# Fixed B1 confirmatory report — S2-lite v20c','',
        'Both fixed methods FAIL the locked seven-criterion conjunction. Authorized S2-lite completed once on stored canonical Mac scores: 1,400 samples / 200 sources, all 23 groups, 1,000 source resamples, seed 20261108, 4,600 Holm slots. No render or metric request was repeated. Earlier S2 failures remain historical evidence; the independent implementation and its FAD-only reproduction amendment are recorded in docs/v20/S2_LITE_AMENDMENT.md.','',
        '| Criterion (All) | B1-0 | B1-C |','|---|---|---|']
    labels=['SSIM lower CI > 0 vs S','PQ delta >= -0.10','KL <= 1.05 times S',
        'One fidelity metric beats X and blend with CI','Complete group reporting',
        'Mean/per-attribute target guard','SSIM/guard dominance over residual lambda=1']
    for i,label in enumerate(labels,1):
        lines.append('| '+str(i)+': '+label+' | '+' | '.join(fixed['verdicts'][m]['criteria'][str(i)] for m in methods)+' |')
    lines += ['', '| Group | B1-0 C1–C7 | B1-C C1–C7 |','|---|---|---|']
    for g in fixed['groups']:
        lines.append('| '+g['group']+' | '+' | '.join('/'.join(g['verdicts'][m]['criteria'].values()) for m in methods)+' |')
    lines += ['', '| All contrast | Delta [95% source CI] | Holm adjusted p |','|---|---|---|']
    g=fixed['groups'][0]
    for m in methods:
        for b in ('sonicmaster','input','blend_0p5','vrg_residual_1'):
            for metric in ('ssim','pq','kl_x1000'):
                c=contrast(g,m,metric,b)
                lines.append(f"| {m} − {b}, {metric} | {delta(c)} | {c['holm']['adjusted_p']:.6g} |")
    lines += ['', 'All-group target deterioration averages: '+', '.join(f"{m} {g['guards'][m]['average']:.6f}" for m in methods)+'. The locked mean limit is 0.02 and eligible-attribute limit 0.05. All per-group contrasts, guards, raw/adjusted p-values and FAD intervals are in the sealed result; percentile CIs are not simultaneous intervals. FAD and guard CIs retain descriptive status and reserved Holm slots.','',
        'RMS interpretation: see RMS_LEVEL_NOTE_v19.md. The fixed ratio clamp limits volume restoration; smoothing can reduce some spectral error while compromising dynamics and PQ. The compression attribute dynamic_range_std is level-sensitive. These observations do not alter any criterion and do not select M1 from official-test values.','',
        f"Evidence: `{receipt['fixed']['path']}` (SHA256 `{receipt['fixed']['sha256']}`)."]
    Path('docs/v16/B1_TEST_REPORT.md').write_text('\n'.join(lines)+'\n')
    path=Path('docs/v16/FIDELITY_BUDGET.md');text=path.read_text()
    start=text.index('B1 recovery is NOT EVALUABLE:');end=text.index('\n\n| Group',start)
    text=text[:start]+('B1 recovery is now available from the single v20c S2-lite analysis. The original X/V/S columns below remain on their published original support. The final column separately reports B1−S on canonical common support; do not combine these columns arithmetically. Both fixed methods FAIL the seven-criterion conjunction; see B1_TEST_REPORT.md. Approved KL/PQ/lag amendments and original parity limitations remain unchanged.')+text[end:]
    groupmap={g['group'].replace('attribute:','type:'):g for g in fixed['groups']}
    updated=[]
    for line in text.splitlines():
        if line.startswith('| ') and line.split('|')[1].strip() in groupmap:
            g=groupmap[line.split('|')[1].strip()]
            line=line.replace('NA — S2 STOP','; '.join(m+'−S '+delta(contrast(g,m,'ssim')) for m in methods))
        updated.append(line)
    path.write_text('\n'.join(updated)+'\n')
    report=['# Phase A complete — v20c','',
        'Verified: single stored-score S2-lite run COMPLETE; fixed B1 confirmatory and C* EXPLORATORY each cover 1,400 samples, 200 sources and 23 groups. Zero new audio/metric/model calls. Synthetic controls and amended reproduction receipts passed before the official launch.','',
        '| Method | Label | Verdict | SSIM delta vs S [95% CI] | PQ delta vs S [95% CI] |','|---|---|---|---|---|']
    for r,ms in [(fixed,methods),(selected,('B1-selected',))]:
        for m in ms:
            g=r['groups'][0]
            report.append(f"| {m} | {r['scientific_label']} | {r['verdicts'][m]['status']} | {delta(contrast(g,m,'ssim'))} | {delta(contrast(g,m,'pq'))} |")
    report += ['', 'C* all-group criteria: '+ '/'.join(selected['verdicts']['B1-selected']['criteria'].values())+'. Its PQ and KL criteria fail. C6/C7 remain NA because the frozen official-validation normalizers omit seven types; no normalization is imputed.','',
        '| C* group | C1–C7 | SSIM delta vs S [95% CI] | PQ delta vs S [95% CI] |','|---|---|---|---|']
    for g in selected['groups']:
        report.append('| '+g['group']+' | '+'/'.join(g['verdicts']['B1-selected']['criteria'].values())+' | '+delta(contrast(g,'B1-selected','ssim'))+' | '+delta(contrast(g,'B1-selected','pq'))+' |')
    absent=selected['validation_absent_stratum']
    report += ['', 'Validation-absent stratum: '+', '.join(absent['attributes'])+f"; {absent['samples']} samples contain at least one absent label. Their raw target errors and separate group results are preserved in selected/result.json. C* has 2,300 Holm slots; fixed B1 has 4,600. No result is a selection decision.",'',
        'Failure-mode lesson: B1 recovers much of spectral similarity while sacrificing PQ and failing the KL/target guards. The frozen ratio clamp restricts gain on the volume group. Spectral smoothing and dynamics preservation are different requirements; the level-sensitive compression attribute also responds to gain. The descriptive RMS note accompanies these results and does not repair a failed criterion. M1 decisions remain restricted to the registered train cohorts.','',
        f"Analysis CPU time {receipt['cpu_s']:.3f} s; elapsed {receipt['wall_s']:.3f} s. Reproduction deviation: nine FAD cells alone use the explicitly approved absolute 1e-6 tolerance; all other tolerances are unchanged. No analysis restart.",'',
        f"Evidence: `{BASE}/result.json`; fixed SHA256 `{receipt['fixed']['sha256']}`; C* SHA256 `{receipt['selected']['sha256']}`. Full fixed criteria/comparator reporting: docs/v16/B1_TEST_REPORT.md. RMS: docs/v16/RMS_LEVEL_NOTE_v19.md."]
    Path('docs/v20/REPORT_PHASE_A.md').write_text('\n'.join(report)+'\n')
    print(json.dumps(dict(status='PASS',fixed_groups=23,selected_groups=23,metric_calls=0,cpu_s=receipt['cpu_s'])))

if __name__=='__main__': main()
