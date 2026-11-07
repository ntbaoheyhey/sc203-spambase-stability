"""Append-only descriptive M4 analysis; no model fitting, test reads or selection."""
from common import *
import csv
import math
import numpy as np
import soundfile as sf
from sonic_panel.v7b_analysis import GramFrechet

METRICS = ['mel_ssim', 'mr_stft', 'lsd', 'si_sdr', 'pq']
DIRECTION = dict(zip(METRICS, [1, -1, -1, 1, 1]))
ALPHAS = [0, .25, .5, .75, 1, 1.25]
SEED = 13007
B = 10000
V5 = Path('outputs/v5_panel_20261106T025157Z')
B1 = V5/'b1/download/outputs'/V5.name/'b1/panel'
DEST = OUT/'m4'
FLAG = 'P13 FAIL: independent CLAP cache difference 0.000107280921027 > 0.0001'


def csvwrite(path, rows):
    with Path(path).open('x', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def verified(pin):
    assert sha(pin['path']) == pin['sha256'], pin['path']
    return Path(pin['path'])


def percentile(v):
    return np.percentile(v, [2.5, 97.5]).tolist()


def main():
    ctx = launch('m4-analysis', 'scripts/v14/m4_analysis.py', parameters={'bootstrap': B, 'seed': SEED})
    lock = mutex()
    DEST.mkdir()
    manifest = read(V12/'pilot-cache-manifest.json')
    cache = np.load(verified(manifest['cache']), allow_pickle=False)
    rows = read(verified(manifest['rows'])); y = cache['y']; emb = cache['emb']; target = cache['target']
    assert y.shape == (64, 6, 5) and len({r['source_id'] for r in rows}) == 64
    ix = np.random.default_rng(SEED).integers(64, size=(B, 64))
    with (DEST/'bootstrap-indices.npy').open('xb') as f: np.save(f, ix, allow_pickle=False)
    ids = [r['source_id'] for r in rows]
    sources = [artifact(V12/'pilot-cache-manifest.json'), manifest['cache'], manifest['rows']]
    means, front, audit, per = [], [], [], []
    systems = {}
    for j, name in enumerate(['Copy', 'alpha_0.25', 'alpha_0.5', 'alpha_0.75', 'SonicMaster', 'alpha_1.25']):
        systems[('v5-64', name)] = (y[:, j], emb[:, j])
    # Oracle and fitted pilot are separate from the fixed blend panel. Same IDs,
    # but no pooling or extra independent sample count.
    previous = list(csv.DictReader((V12/'m4-per-source.csv').open()))
    for name in ['PQ_feasible_oracle', 'M3_selected_OOF']:
        table = {r['source_id']: r for r in previous if r['method'] == name}
        assert set(table) == set(ids)
        aa = np.array([ALPHAS.index(float(table[s]['alpha'])) for s in ids])
        values = np.array([[float(table[s][m]) for m in METRICS] for s in ids])
        assert np.array_equal(values, y[np.arange(64), aa])
        systems[('M3-pilot', name)] = (values, emb[np.arange(64), aa])
    for name, j in [('Copy', 0), ('SonicMaster', 4)]:
        systems[('M3-pilot', name)] = (y[:, j], emb[:, j])
    sources.append(artifact(V12/'m4-per-source.csv'))
    # 48 configurations, not 48 sources: verify the exact same 64-source order.
    active = read(V5/'b2/active-run.json'); check = read(verified({'path': active['verification'], 'sha256': active['verification_sha256']}))
    cp = Path(active['evidence'])/'b2-carry.json'; assert sha(cp) == check['carry_sha256']
    carry = read(cp); spec = read(V5/'b2/sweep-spec.json')
    assert carry['spec_sha256'] == sha(V5/'b2/sweep-spec.json')
    source_map = {r['source_id']: r['id'] for r in spec['rows']}; assert set(source_map) == set(ids)
    rr = {(r['run_id'], r['id']): r for r in carry['records']}
    runs = [r for r in spec['runs'] if not r['repeat']]; assert len(runs) == 48
    for run in runs:
        records = [rr[(run['run_id'], source_map[s])] for s in ids]
        systems[('v7b-F1-48', run['run_id'])] = (np.array([[r['metrics'][m] for m in METRICS] for r in records]), np.array([r['embedding'] for r in records]))
    for name, j in [('Copy', 0), ('SonicMaster', 4)]: systems[('v7b-F1-48', name)] = (y[:, j], emb[:, j])
    sources += [artifact(cp), artifact(V5/'b2/sweep-spec.json')]
    tm = cache['tm'].copy(); tm[:, 3] = np.nan  # self SI-SDR is infinite; no fabricated finite cap.
    for dataset in ['v5-64', 'v7b-F1-48', 'M3-pilot']: systems[(dataset, 'Target_oracle')] = (tm, target)
    for (dataset, method), (values, ee) in systems.items():
        stop()
        for j, metric in enumerate(METRICS):
            if not np.isfinite(values[:, j]).all(): continue
            vector = values[:, j]; low, high = percentile(vector[ix].mean(1))
            item = dict(dataset=dataset, method=method, metric=metric, mean=float(vector.mean()), ci_low=low, ci_high=high, n_sources=64, bootstrap=B, diagnostic_flag='')
            means.append(item)
            if len(means) % 16 == 0: audit.append(dict(kind='mean', row=item, values=vector.tolist()))
        # Set-level FAD CI uses the same source resamples; no per-source FAD.
        gf = GramFrechet(ee, target); point = gf(np.arange(64))
        fb = np.array([gf(k) for k in ix]); low, high = percentile(fb)
        means.append(dict(dataset=dataset, method=method, metric='fad_clap', mean=point, ci_low=low, ci_high=high, n_sources=64, bootstrap=B, diagnostic_flag=FLAG))
        if method in ['Copy', 'SonicMaster', 'M3_selected_OOF']:
            with (DEST/(dataset+'-'+method+'-fad.npy')).open('xb') as f: np.save(f, fb, allow_pickle=False)
        for i, row in enumerate(rows):
            per.append(dict(dataset=dataset, method=method, source_id=row['source_id'], **{m:float(values[i,j]) if np.isfinite(values[i,j]) else '' for j,m in enumerate(METRICS)}))
        print('means', dataset, method, flush=True)
    csvwrite(DEST/'means.csv', means); csvwrite(DEST/'per-source.csv', per)
    for dataset in sorted({d for d,_ in systems}):
        for metric in METRICS[:4]+['fad_clap']:
            d = DIRECTION.get(metric, -1)
            lookup = {(r['method'],r['metric']):r for r in means if r['dataset']==dataset}
            methods = [m for ds,m in systems if ds==dataset and (m,metric) in lookup]
            for method in methods:
                x, pq = lookup[(method,metric)], lookup[(method,'pq')]
                dom = [other for other in methods if d*lookup[(other,metric)]['mean']>=d*x['mean'] and lookup[(other,'pq')]['mean']>=pq['mean'] and (d*lookup[(other,metric)]['mean']>d*x['mean'] or lookup[(other,'pq')]['mean']>pq['mean'])]
                # Oracle reference should not hide the feasible frontier.
                feasible_dom = [o for o in dom if 'oracle' not in o.lower()]
                front.append(dict(dataset=dataset,method=method,reference_metric=metric,reference_mean=x['mean'],reference_ci_low=x['ci_low'],reference_ci_high=x['ci_high'],pq_mean=pq['mean'],pq_ci_low=pq['ci_low'],pq_ci_high=pq['ci_high'],nondominated_including_oracle=not dom,nondominated_deployable=not feasible_dom if 'oracle' not in method.lower() else '',dominated_by='|'.join(dom),diagnostic_flag=FLAG if metric=='fad_clap' else ''))
    csvwrite(DEST/'pareto.csv', front)
    severity = []; audio_pins = []
    for row in rows:
        ip=B1/'audio'/row['id']/'input.flac'; tp=B1/'audio'/row['id']/'target.flac'
        a,sr=sf.read(ip,dtype='float64',always_2d=True); b,tr=sf.read(tp,dtype='float64',always_2d=True)
        assert sr==tr==44100
        a,b=a[:1320960],b[:1320960]; den=np.mean(b*b)
        ratio=float(np.sqrt(np.mean((a-b)**2)/den)) if den>0 else None
        label='zero_target' if ratio is None else ['lt_0.1','0.1_to_0.3','0.3_to_1','ge_1'][np.searchsorted([.1,.3,1],ratio,side='right')]
        severity.append(dict(source_id=row['source_id'],group=row['group'],specifics='|'.join(row['specifics']),rms_relative_error=ratio,bin=label))
        audio_pins += [artifact(ip),artifact(tp)]
    csvwrite(DEST/'degradation.csv', severity)
    groups = {'all': list(range(64))}
    for field in ['group','bin']:
        for label in sorted({r[field] for r in severity}): groups[field+':'+label]=[i for i,r in enumerate(severity) if r[field]==label]
    for label in sorted({s for r in rows for s in r['specifics']}): groups['specific:'+label]=[i for i,r in enumerate(rows) if label in r['specifics']]
    noops=[]
    for group, members in groups.items():
        n=len(members); indices=np.random.default_rng(SEED).integers(n,size=(B,n))
        for j,metric in enumerate(METRICS):
            delta=DIRECTION[metric]*(y[members,0,j]-y[members,4,j]); win=(delta>0).astype(float)
            wl,wh=percentile(win[indices].mean(1)); dl,dh=percentile(delta[indices].mean(1))
            item=dict(dataset='v5-64',group=group,metric=metric,n_sources=n,copy_wins=int(win.sum()),model_wins=int((delta<0).sum()),ties=int((delta==0).sum()),copy_win_probability=float(win.mean()),prob_ci_low=wl,prob_ci_high=wh,copy_favorable_delta=float(delta.mean()),delta_ci_low=dl,delta_ci_high=dh,small_group=n<8,scope='exploratory pointwise; no multiplicity or confirmation claim')
            noops.append(item)
            if len(noops)%10==0 or group=='all':audit.append(dict(kind='noop',row=item,values=delta.tolist()))
    csvwrite(DEST/'noop-subgroups.csv', noops)
    put(DEST/'audit-plan.json', {'aggregate_samples':audit,'coverage_rule':'at least 5% mean rows and no-op rows, independently recompute every displayed numeric statistic on selected rows; FAD audited separately','bootstrap':B,'seed':SEED})
    result={'utc':now(),'status':'complete','datasets':{'v5-64':{'sources':64,'fixed_blends':6},'v7b-F1-48':{'sources':64,'inference_configs':48},'M3-pilot':{'sources':64,'scope':'selected OOF + oracle, reused values; selection bias'},'R2':{'status':'blocked'},'R2-alt':{'status':'pilot only; no full outputs'}},'same_64_sources_not_independent_cohorts':True,'mean_rows':len(means),'pareto_rows':len(front),'subgroup_rows':len(noops),'sources':sources,'audio_pins':audio_pins,'bootstrap_indices':artifact(DEST/'bootstrap-indices.npy'),'test_read':False,'fit_or_selection':False,'CLAP_flag':FLAG,'target_self_sisdr':'undefined/infinite excluded, never capped to100','frontier':'raw finite-system mean frontier, not significance; oracle marked separately','degradation':'RMS(input-target)/RMS(target) on locked1320960 support; bins fixed before analysis, not statistically independent of target-based metrics'}
    put(DEST/'summary.json',result)
    record(ctx,'v14_m4_analysis',[DEST/'summary.json',DEST/'audit-plan.json'],metrics=list(DEST.glob('*.csv')),status='complete')

if __name__=='__main__': main()
