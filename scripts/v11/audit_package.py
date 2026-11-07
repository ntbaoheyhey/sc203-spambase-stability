"""Independent scalar figure/table checks and immutable local closeout audit."""
import csv, math, re, statistics, subprocess, time
from common import *

def rows(path):
    return list(csv.DictReader(P(path).open()))

def ranks(values):
    result=[0.]*len(values)
    ordered=sorted(range(len(values)),key=values.__getitem__)
    left=0
    while left<len(values):
        right=left+1
        while right<len(values) and values[ordered[right]]==values[ordered[left]]:
            right+=1
        rank=(left+1+right)/2
        for i in ordered[left:right]:result[i]=rank
        left=right
    return result

def main():
    ctx=launch('package_audit','scripts/v11/audit_package.py',180)
    checks=[]
    def compare(name,actual,expected):
        error=abs(actual-expected)
        checks.append({'check':name,'absolute_error':error})
        assert error<=1e-10,(name,error)
    source=rows(OUT/'pilot-per-source.csv')
    # Scalar means independently validate all paired-metric values in F1.
    for row in rows(OUT/'figures/F1_blend.csv'):
        if row['metric']=='fad_clap':continue
        values=[float(r[row['metric']]) for r in source if r['method']==row['method']]
        compare('F1 '+row['method']+' '+row['metric'],math.fsum(values)/len(values),float(row['mean']))
    # Average tied ranks + scalar Pearson, independent of scipy.stats.spearmanr.
    metrics=['mel_ssim','mr_stft','lsd','si_sdr','pq']
    model=sorted([r for r in source if r['method']=='alpha_1.0'],key=lambda r:r['source_id'])
    ranked={m:ranks([float(r[m]) for r in model]) for m in metrics}
    for row in rows(OUT/'figures/F5_correlations.csv'):
        if row['metric'] not in metrics:continue
        for m in metrics:
            compare('F5 '+row['metric']+' '+m,statistics.correlation(ranked[row['metric']],ranked[m]),float(row[m]))
    hpo=read(OUT/'pilot-hpo.json')
    prediction=rows(hpo['best']['prediction']['path'])
    assert all(float(r['alpha'])==0 for r in prediction)
    for m in metrics:
        rr=next(r for r in rows(OUT/'figures/T2_pilot.csv') if r['method']=='ARM selected OOF' and r['metric']==m)
        compare('T2pilot '+m,math.fsum(float(r[m]) for r in prediction)/len(prediction),float(rr['mean']))
    table=rows(OUT/'figures/T2_pilot.csv')
    tex=P('paper/v11/render.tex').read_text()
    manuscript_checks=[]
    for m in metrics+['fad_clap']:
        values=[float(next(r for r in table if r['metric']==m and r['method']==method)['mean']) for method in ['Copy','SonicMaster','Oracle (target-dependent)','ARM selected OOF']]
        expected=m.replace('_',r'\_')+' & '+' & '.join(f'{v:.5f}' for v in values)
        assert expected in tex
        manuscript_checks.append({'metric':m,'numeric_cells_checked':len(values),'exact_formatted_match':True})
    # Registry artifact hashes and listening audio hashes are checked independently.
    assets=[a for r in map(json.loads,REG.read_text().splitlines()) for a in r['metrics']+r['artifacts']]
    for a in assets:assert sha(a['path'])==a['sha256'],a['path']
    listening=read(OUT/'listening/manifest.json')
    for a in listening['audio']:assert sha(a['path'])==a['sha256'],a['path']
    a0=read(OUT/'a0-audit-20261107T134644Z.json')
    ledger=P('outputs/v8_20261107T051659Z/budget-ledger.json')
    assert sha(ledger)==a0['ledger']['sha256']
    lockchecks={}
    for name,old in a0['locks'].items():
        path=P('outputs/v8_20261107T051659Z')/name
        assert sha(path)==old['sha256']
        for dependency,digest in read(path)['files'].items():assert sha(dependency)==digest
        lockchecks[str(path)]=artifact(path)
    assert sha('docs/v11/PREREG_v11.md')==ctx['prereg']['sha256']
    before=subprocess.check_output(['git','show','60be697:registry/runs.jsonl'])
    assert REG.read_bytes().startswith(before)
    intents=sorted(str(p) for p in P('outputs/v8_20261107T051659Z').rglob('*submission*intent*.json'))
    assert not intents
    report={'utc':now(),'status':'PASS_aggregation_and_integrity','checks':checks,'paired_F1_fraction':1,'F5_fraction':1,'paired_T2_pilot_fraction':1,'manuscript_checks':manuscript_checks,'manuscript_metric_cells_fraction':1,'registry_hashes_checked':len(assets),'listening_audio_hashes_checked':len(listening['audio']),'ledger':artifact(ledger),'charged_t4_hours':read(ledger)['charged_t4_hours'],'locks':lockchecks,'registry_append_only_since':'60be697','submission_intents_v8':intents,'limitations':['F6 descriptive spectra not independently re-estimated','learned PQ/CLAP not independently rescored','CPU teardown, shell, web and compiler subprocess time excluded from phase accounting'],'wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start']}
    put(OUT/'final-local-audit.json',report)
    record(ctx,'package_audit','stat',{'tolerance':1e-10,'method':'scalar fsum, independent tied ranks, scalar Pearson, manuscript cell exact formatting'},[OUT/'final-local-audit.json'],parent='figures_v11')
    print('package checks',len(checks),'manuscript cells',sum(r['numeric_cells_checked'] for r in manuscript_checks))

if __name__=='__main__':main()
