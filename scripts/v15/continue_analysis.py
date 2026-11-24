"""Run the sealed v8 reproduction analysis through a verified v15 device adapter."""
from common import *
import argparse
import importlib.util
import numpy as np
from threadpoolctl import threadpool_limits
from sonic_v8.statistics import weighted_frechet, frechet_scipy
from sonic_panel.metrics import frechet_distance

METRICS=OUT/'r2-alt-cpu-metrics'
DEST=OUT/'r2-alt-analysis-adapter'
GROUPS=[g+'-fad_'+k for g in ('all','single','multi') for k in ('original','v5')]


def gather():
    stop()
    result=read(METRICS/'result.json')
    assert result['status']=='complete' and result['completed']==474
    assert len(result['receipts'])==1422 and len(result['independent_checks'])==144
    assert all(r['pass'] and r['clap_pass'] for r in result['independent_checks'])
    pins={r['path']:r['sha256'] for r in result['receipts']}
    rows=[json.loads(line) for line in (V8/'r2-manifest.jsonl').read_text().splitlines()]
    assert len(rows)==len({r['source_id'] for r in rows})==474
    roles=['baseline','input','target']
    metrics={role:[] for role in roles}
    emb={kind:{role:[] for role in roles} for kind in ['original','v5']}
    records=[]
    for row in rows:
        for role in roles:
            path=METRICS/'metrics'/role/(row['id']+'.json')
            assert sha(path)==pins[str(path)]
            record=read(path);assert record['id']==row['id']
            metrics[role].append(record['metrics'])
            records.append({'key':['R2-alt',role,row['id']],'metric_receipt':str(path),'metric_receipt_sha256':sha(path),
                            'inference_device':'mps','metric_device':'cpu','label':'DEVICE DEVIATION'})
            for kind,subdir in [('original','original_clap'),('v5','metrics')]:
                ep=METRICS/subdir/role/(row['id']+'.npy')
                assert sha(ep)==read(ep.with_suffix('.json'))['embedding_sha256']
                emb[kind][role].append(np.load(ep,allow_pickle=False))
    arrays={k:{role:np.stack(values) for role,values in by.items()} for k,by in emb.items()}
    for k in arrays:
        for role in roles:assert arrays[k][role].shape==(474,512)
    evidence={str(METRICS/'result.json'):sha(METRICS/'result.json')}
    evidence[str(OUT/'original-clap-preflight/result.json')]=sha(OUT/'original-clap-preflight/result.json')
    return rows,metrics,arrays,evidence,records


def prepare():
    rows,metrics,embeddings,evidence,records=gather()
    DEST.mkdir(exist_ok=True)
    metadata={'scope':'partial reproduction on the locked 474-source cohort','label':'DEVICE DEVIATION',
              'inference_device':'mps','metric_device':'cpu','original_fad':'HTSAT-tiny CPU, original worker preprocessing',
              'v5_fad':'HTSAT-base FAD-CLAP CPU v2; separate sensitivity metric',
              'baseline_test83_exception':True,'selection_on_test':False,
              'sealed_aggregate':artifact('scripts/v8/aggregate_r2.py'),
              'sealed_statistics':artifact('src/sonic_v8/statistics.py'),'evidence':evidence}
    for name in ['r1-lock.json','r2-analysis-code-lock.json','audio-adapter-lock.json']:
        for path,expected in read(V8/name)['files'].items():assert sha(path)==expected
    complete=DEST/'adapter.json'
    if complete.exists():
        assert read(complete)==metadata
        assert (DEST/'paper-numbers.json').read_bytes()==(V8/'paper-numbers.json').read_bytes()
        assert [json.loads(line) for line in (DEST/'registry.jsonl').read_text().splitlines()]==records
    else:
        assert not any(DEST.iterdir()),'Interrupted adapter preparation requires reconciliation'
        with (DEST/'paper-numbers.json').open('xb') as stream:stream.write((V8/'paper-numbers.json').read_bytes())
        with (DEST/'registry.jsonl').open('x') as stream:
            for r in records:stream.write(json.dumps(r,ensure_ascii=False)+'\n')
        put(complete,metadata)
    return rows,metrics,embeddings,evidence


def independent_fad_checks(rows,embeddings):
    path=DEST/'independent-fad.json'
    if path.exists():
        assert read(path)['status']=='PASS'
        return
    indices=sorted(range(len(rows)),key=lambda i:hashlib.sha256((str(rows[i]['source_id'])+'v15-full-independent').encode()).hexdigest())[:48]
    draws=np.random.default_rng(9203).integers(48,size=(3,48))
    checks=[]
    for kind in ['original','v5']:
        for role in ['input','baseline']:
            x,y=embeddings[kind][role][indices],embeddings[kind]['target'][indices]
            for draw in [np.arange(48),*draws]:
                a=weighted_frechet(x,y,np.bincount(draw,minlength=48))
                b=frechet_distance(x[draw],y[draw])
                d=frechet_scipy(x[draw],y[draw])
                error=max(abs(a-b),abs(a-d))
                checks.append({'kind':kind,'role':role,'max_abs_error':error,'tolerance':1e-7,'pass':error<=1e-7})
    result={'utc':now(),'status':'PASS' if all(r['pass'] for r in checks) else 'FAIL',
            'sources':48,'ids':[rows[i]['id'] for i in indices],'checks':checks}
    put(path,result)
    assert result['status']=='PASS','FAD arithmetic check failed; preserve and stop'


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--only-fad',choices=GROUPS)
    parser.add_argument('--slot',type=int,choices=[1,2],default=2)
    args=parser.parse_args()
    stamp=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    ctx=launch('r2-alt-analysis-'+stamp,'scripts/v15/continue_analysis.py',
               parameters={'only_fad':args.only_fad,'bootstrap':10000,'seed':9203,'device':'CPU'})
    locks=[mutex('r2-alt-analysis'),mutex('heavy-cpu-slot-'+str(args.slot))]
    limits=threadpool_limits(limits=1)
    gathered=prepare()
    independent_fad_checks(gathered[0],gathered[2])
    spec=importlib.util.spec_from_file_location('sealed_r2_aggregate','scripts/v8/aggregate_r2.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    module.OUT=DEST
    module.gather=lambda:gathered
    module.main(args.only_fad)
    result=DEST/('stage-'+stamp+'.json')
    put(result,{'utc':now(),'status':'complete','only_fad':args.only_fad,
                'adapter':artifact(DEST/'adapter.json'),'independent':artifact(DEST/'independent-fad.json'),
                'final_summary':artifact(DEST/'r2-analysis/summary.json') if (DEST/'r2-analysis/summary.json').exists() else None,
                'wall_s':time.monotonic()-ctx['start'],'label':'DEVICE DEVIATION','test_selection':False})
    record(ctx,'v15_r2_alt_analysis_'+stamp,[result])


if __name__=='__main__':main()
