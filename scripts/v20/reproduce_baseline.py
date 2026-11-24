"""Reproduce original-support baseline receipts; never read fixed-B1 scores."""
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.linalg import sqrtm
from threadpoolctl import threadpool_limits
import s2_lite as s

ROOT=Path('outputs/v16_20261108T162135Z'); LIGHT=ROOT/'local-only/run1400_handoff_light'
def read(p):return json.loads(Path(p).read_text())
def pin(p):return dict(path=str(p),sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())

def main(*, fad_tolerance=1e-9, destination=None):
    assert not Path('STOP').exists()
    fixture=read(ROOT/'v20b/synthetic.json'); assert fixture['status']=='PASS'
    assert pin('scripts/v20/s2_lite.py')==fixture['sources'][0]
    meta=pd.read_csv(LIGHT/'manifest1400.csv',dtype={'source_id':str})
    scores=pd.read_csv(LIGHT/'raw_metrics/evaluation/per_sample.csv',dtype={'source_id':str})
    assert len(meta)==1400 and meta.source_id.nunique()==200
    assert not scores.duplicated(['sample_id','branch','metric']).any()
    pivot=scores[scores.metric=='ssim'].pivot(index=['sample_id','source_id'],columns='branch',values='value').reset_index()
    expected=read(ROOT/'baseline-reports/fidelity_budget.json'); cells=[]
    for row in expected['groups']:
        name=row['group']
        part=meta if name=='All' else meta[meta.degradation_group==name] if not name.startswith('type:') else meta[meta.degradations_specifics.map(lambda x:name[5:] in x.split(';'))]
        frame=pivot[pivot.sample_id.isin(part.sample_id)].copy()
        frame['codec_V_minus_X']=frame.vae-frame.input; frame['restoration_S_minus_V']=frame.sonicmaster-frame.vae; frame['total_S_minus_X']=frame.sonicmaster-frame.input
        for metric,exp in row['values'].items():
            got=s.bootstrap(frame.source_id,frame[metric]); dif={k:abs(got[k]-exp[k]) for k in ('mean','ci_low','ci_high')}
            cells.append(dict(group=name,contrast=metric,actual=got,expected=exp,error=dif,pass_point=dif['mean']<=1e-9,pass_ci=dif['ci_low']==0 and dif['ci_high']==0))
    table3=[]; summary=pd.read_csv(LIGHT/'raw_metrics/evaluation/summary.csv')
    for row in summary.to_dict('records'):
        if row['metric'] not in ('ssim','kl_x1000'):continue
        part=scores[(scores.metric==row['metric']) & (True if row['subset']=='All' else (scores.group=='Single')==(row['subset']=='Single'))]
        for b in ('input','vae','sonicmaster'):
            value=float(part[part.branch==b].value.mean()); exp=row[b]
            table3.append(dict(group=row['subset'],branch=b,metric=row['metric'],actual=value,expected=exp,error=abs(value-exp),passed=abs(value-exp)<=1e-9))
    pq=pd.DataFrame([dict(sample_id=r['sample_id'],branch=r['branch'],value=r['scores']['PQ']) for r in map(json.loads,(LIGHT/'raw_metrics/fad_pq/pq_records.jsonl').read_text().splitlines()) if r['branch']!='clean']).merge(meta[['sample_id','degradation_group']],on='sample_id',validate='many_to_one')
    for row in read(LIGHT/'raw_metrics/fad_pq/audiobox_pq_summary.json')['rows']:
        if row['branch']=='clean':continue
        part=pq[(pq.branch==row['branch']) & (True if row['group']=='all' else (pq.degradation_group=='Single')==(row['group']=='single'))]
        value=float(part.value.mean()); exp=row['scores']['PQ']
        table3.append(dict(group=row['group'],branch=row['branch'],metric='pq',actual=value,expected=exp,error=abs(value-exp),passed=abs(value-exp)<=1e-9))
    z=np.load(LIGHT/'raw_metrics/fad_pq/clap_embeddings.npz',allow_pickle=False)
    fad_expected=read(LIGHT/'raw_metrics/fad_pq/fad_clap.json')['rows']
    for group in ('all','single','double_triple'):
        part=meta if group=='all' else meta[(meta.degradation_group=='Single')==(group=='single')]
        vectors={b:np.stack([z[f'{sid}::{b}'] for sid in part.sample_id]) for b in ('input','vae','sonicmaster')}
        vectors['clean']=np.stack([z[f'{sid}::clean'] for sid in part.source_id]); estimator=s.FAD(part.source_id,vectors)
        values=estimator.values(np.ones(len(estimator.units)),('input','vae','sonicmaster'))
        for b in ('input','vae','sonicmaster'):
            exp=next(r['fad_clap'] for r in fad_expected if r['group']==group and r['branch']==b)
            a,c=vectors[b],vectors['clean']; ca,cc=np.cov(a,rowvar=False),np.cov(c,rowvar=False)
            original=float((a.mean(0)-c.mean(0))@(a.mean(0)-c.mean(0))+np.trace(ca+cc-2*sqrtm(ca@cc).real))
            table3.append(dict(group=group,branch=b,metric='fad_clap',actual=values[b],expected=exp,error=abs(values[b]-exp),passed=abs(values[b]-exp)<=fad_tolerance,original_sqrtm_replay=original,original_sqrtm_error=abs(original-exp)))
    passed=all(r['pass_point'] and r['pass_ci'] for r in cells) and all(r['passed'] for r in table3)
    sources=[LIGHT/'manifest1400.csv',LIGHT/'raw_metrics/evaluation/per_sample.csv',ROOT/'baseline-reports/fidelity_budget.json',LIGHT/'raw_metrics/evaluation/summary.csv',LIGHT/'raw_metrics/fad_pq/pq_records.jsonl',LIGHT/'raw_metrics/fad_pq/audiobox_pq_summary.json',LIGHT/'raw_metrics/fad_pq/clap_embeddings.npz',LIGHT/'raw_metrics/fad_pq/fad_clap.json']
    result=dict(status='PASS' if passed else 'STOP_BASELINE_REPRODUCTION',fidelity_budget=cells,table3=table3,source_resamples=1000,seed=20261108,new_metric_calls=0,B1_values_read=False,inputs=list(map(pin,sources)),implementation=pin('scripts/v20/s2_lite.py'),validation=pin(ROOT/'v20b/synthetic.json'),rng_consumption_difference=False)
    result['fad_tolerance']=fad_tolerance
    p=Path(destination) if destination else ROOT/'v20b/baseline-reproduction.json'
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x') as f:json.dump(result,f,indent=2,allow_nan=False); f.write('\n')
    print(json.dumps(dict(status=result['status'],budget_cells=len(cells),max_budget_error=max(max(r['error'].values()) for r in cells),table3_cells=len(table3),failed=[r for r in table3 if not r['passed']])))

if __name__=='__main__':
    with threadpool_limits(limits=2):main()
