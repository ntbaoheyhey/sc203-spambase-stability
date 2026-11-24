"""Descriptive Kaggle/Mac baseline calibration on the same 50 stored samples."""
import json
from pathlib import Path
import time
import numpy as np
import soundfile as sf
from metric_runtime import Metrics,FRAMES,sha,write

def main(spec):
    start=time.monotonic();out=Path('calibration');out.mkdir(exist_ok=False)
    files={p.name:p for p in Path('/kaggle/input').rglob('*.wav')}
    engine=Metrics(spec);done=[]
    for row in spec['rows']:
        wavs={}
        for b,pin in row['audio'].items():
            path=files[row['sample_id']+'_'+b+'.wav'];assert sha(path)==pin['sha256']
            wave,sr=sf.read(path,always_2d=True,dtype='float64')
            assert sr==44100 and len(wave)>=FRAMES
            prefix=out/(row['sample_id']+'_'+b+'.wav')
            sf.write(prefix,wave[:FRAMES],sr,subtype='PCM_16')
            assert sha(prefix)==pin['prefix_sha256'],'Canonical prefix hash mismatch'
            wavs[b]=prefix
        records=[]
        for b in ('input','vae','sonicmaster'):
            cheap=engine.score(wavs[b],wavs['clean'],row['attributes'],'cheap')
            pq=engine.score(wavs[b],None,[],'pq')
            clap=engine.score(wavs[b],None,[],'clap')
            expected=row['expected'][b]
            actual={k:cheap[k] for k in expected if k not in ('pq','embedding')};actual['pq']=pq
            records.append(dict(branch=b,actual=actual,mac={k:v for k,v in expected.items() if k!='embedding'},
                difference={k:actual[k]-expected[k] for k in actual},
                clap_max_abs=float(np.max(np.abs(np.array(clap)-np.array(expected['embedding']))))))
        write(out/(row['sample_id']+'.json'),dict(sample_id=row['sample_id'],source_id=row['source_id'],records=records))
        done.extend(records);print(json.dumps(dict(samples_completed=len(done)//3,total=50)),flush=True)
    metrics=sorted({k for r in done for k in r['difference']})
    summary={}
    for metric in metrics:
        d=np.array([r['difference'][metric] for r in done if metric in r['difference']])
        summary[metric]=dict(n=len(d),bias=float(d.mean()),mae=float(np.abs(d).mean()),max_abs=float(np.abs(d).max()))
    write(out/'result.json',dict(status='COMPLETE_DESCRIPTIVE',samples=50,pairs=len(done),deviations=summary,
        clap_max_abs=max(r['clap_max_abs'] for r in done),wall_s=time.monotonic()-start,gate_changed=False,mixed_machine_table=False))
