"""Baseline-only parity audit in the teammate's NumPy/SciPy version stack."""
from common import *
import importlib.metadata
import csv
import numpy as np
import soundfile as sf
from threadpoolctl import threadpool_limits
from upstream_runtime import MEL, attributes


def main():
    name='parity-numpy2-bomfix'
    ctx=launch(name, 'scripts/v16/parity_numpy2.py',parameters={'tolerance_relative':1e-6,'absolute_floor':1e-12,'new_branches_scored':False})
    guard=mutex('parity-numpy2'); limits=threadpool_limits(limits=1)
    dest=OUT/name; dest.mkdir()
    light=OUT/'local-only/run1400_handoff_light'
    rows=list(csv.DictReader((light/'manifest1400.csv').open(encoding='utf-8-sig')))
    selected=sorted(rows,key=lambda r:hashlib.sha256((r['sample_id']+'v16-parity').encode()).hexdigest())[:50]
    scores={(r['sample_id'],r['branch'],r['metric']):float(r['value']) for r in csv.DictReader((light/'raw_metrics/evaluation/per_sample.csv').open(encoding='utf-8-sig'))}
    inventory={(r['sample_id'],r['branch']):r for r in csv.DictReader((light/'sonicmaster_wav/audio_inventory.csv').open(encoding='utf-8-sig'))}
    versions={n:importlib.metadata.version(n) for n in ['numpy','scipy','librosa','soundfile','scikit-image','pandas']}
    put(dest/'intent.json',{'utc':now(),'versions':versions,'samples':[r['sample_id'] for r in selected],
        'input_inventory':artifact(light/'sonicmaster_wav/audio_inventory.csv'),'metric_script':artifact('scripts/v16/upstream_runtime.py'),
        'protocol':'unchanged upstream get_log_mel reads original length files; no alignment or gain'})
    done=[]
    while selected:
        stop(); progressed=False
        for row in list(selected):
            sid=row['sample_id'];root=OUT/f"local-only/run1400-wavs-sdkfix/k{int(row['execution_shard'])+1}/audio"
            paths={b:root/f'{sid}_{b}.wav' for b in ['input','vae','sonicmaster','clean']}
            if not all(p.exists() for p in paths.values()):continue
            assert all(sha(p)==inventory[(sid,b)]['sha256'] for b,p in paths.items())
            waves={b:sf.read(p,always_2d=True)[0] for b,p in paths.items()}
            mels={b:MEL['get_log_mel'](str(p)) for b,p in paths.items()}
            checks=[]
            for b in ['input','vae','sonicmaster']:
                actual=dict(ssim=float(MEL['compute_ssim'](mels[b],mels['clean'])),
                    kl_x1000=float(MEL['compute_kl'](mels[b],mels['clean'])*1000),
                    **attributes(waves[b],waves['clean'],row['degradations_specifics'].split(';')))
                for metric,value in actual.items():
                    exp=scores[(sid,b,metric)];error=abs(value-exp);tol=max(abs(exp)*1e-6,1e-12)
                    checks.append(dict(branch=b,metric=metric,actual=value,expected=exp,error=error,tolerance=tol,pass_check=error<=tol))
            rec={'utc':now(),'sample_id':sid,'checks':checks,'pass':all(c['pass_check'] for c in checks)}
            put(dest/(sid+'.json'),rec);done.append(rec);selected.remove(row);progressed=True
            print(json.dumps({'done':len(done),'sample_id':sid,'pass':rec['pass'],'failures':[c for c in checks if not c['pass_check']]}),flush=True)
        if not progressed:
            final=OUT/'run1400_download_parallel_receipt.json'
            if final.exists() and read(final)['status']!='complete_verified':break
            time.sleep(20)
    result={'utc':now(),'status':'PASS' if len(done)==50 and all(r['pass'] for r in done) else 'FAIL_OR_INCOMPLETE',
            'completed':len(done),'expected':50,'versions':versions,'new_methods_scored':False,
            'receipts':[artifact(dest/(r['sample_id']+'.json')) for r in done]}
    put(dest/'result.json',result);record(ctx,'v16_parity_numpy2_bomfix',[dest/'result.json'],status=result['status'])


if __name__=='__main__':main()
