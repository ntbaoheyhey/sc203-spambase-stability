"""Train-only controlled perturbations, no method choice or fitting."""
import collections
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time
import numpy as np
from scipy.signal import lfilter
import soundfile as sf
from metric_runtime import FRAMES,Metrics,sha,write
from dev_worker import imported_cache
from ablation_metrics import Extras,all_metrics,import_extra


def shelf(wave,gain,kind):
    assert kind in ('low','high')
    a=10**(gain/40);w=2*np.pi*(200 if kind=='low' else 4000)/44100
    co=np.cos(w);alpha=np.sin(w)*np.sqrt(2)/2;sq=2*np.sqrt(a)*alpha
    if kind=='low':
        b=[a*((a+1)-(a-1)*co+sq),2*a*((a-1)-(a+1)*co),a*((a+1)-(a-1)*co-sq)]
        den=[(a+1)+(a-1)*co+sq,-2*((a-1)+(a+1)*co),(a+1)+(a-1)*co-sq]
    else:
        b=[a*((a+1)+(a-1)*co+sq),-2*a*((a-1)+(a+1)*co),a*((a+1)+(a-1)*co-sq)]
        den=[(a+1)-(a-1)*co+sq,2*((a-1)-(a+1)*co),(a+1)-(a-1)*co-sq]
    return lfilter(b,den,wave,axis=0)


def perturbations(wave,seed):
    for ms in (1,5,20):
        n=int(round(ms*44.1));shifted=np.zeros_like(wave);shifted[n:]=wave[:-n]
        yield 'shift-'+str(ms)+'ms',shifted
    for db in (-3,-1,1,3):yield 'gain-'+str(db)+'dB',wave*10**(db/20)
    for kind in ('low','high'):
        for db in (-1,1):yield 'shelf-'+kind+'-'+str(db)+'dB',shelf(wave,db,kind)
    noise=np.random.default_rng(seed).normal(size=wave.shape)
    noise*=np.sqrt(np.mean(wave**2)/np.mean(noise**2))/100
    yield 'noise-40dB',wave+noise


def main(spec):
    start=time.monotonic();out=Path('sensitivity');out.mkdir(exist_ok=False)
    assert all(r['official_split']=='train' for r in spec['rows'])
    imported=imported_cache();extra_imported=import_extra()
    engine=Metrics(spec);extra=Extras(engine,spec)
    prepared={}
    for p in Path('/kaggle/input').rglob('prepared-audio/result.json'):
        result=json.loads(p.read_text());assert result['status']=='COMPLETE'
        for row in result['rows']:
            if row['role'].startswith('dev-'):prepared[row['id']]=(p.parent/row['id'],row)
    ffmpeg=shutil.which('ffmpeg');assert ffmpeg
    write(out/'run-lock.json',dict(ffmpeg_sha256=sha(ffmpeg),
        ffmpeg_version=subprocess.check_output([ffmpeg,'-version'],text=True).splitlines()[0],
        metric_binding=engine.binding,visqol=spec['visqol'],official_split='train'))
    grouped=collections.defaultdict(list)
    for r in spec['rows']:grouped[r['source_id']].append(r)
    records=[]
    for source,rows in sorted(grouped.items()):
        folder=out/source;folder.mkdir()
        parent,receipt=prepared[rows[0]['id']]
        path=parent/'C.wav';assert sha(path)==receipt['hashes']['C']['wav_sha256']
        clean,sr=sf.read(path,always_2d=True);assert sr==44100 and len(clean)>=FRAMES
        clean=clean[:FRAMES];ref=folder/'reference.wav';sf.write(ref,clean,44100,subtype='PCM_16')
        seed=int.from_bytes(hashlib.sha256(('20261110:'+source).encode()).digest()[:8],'big')
        generated=list(perturbations(clean,seed))
        for codec,ext in (('libmp3lame','mp3'),('aac','m4a')):
            encoded=folder/('encoded.'+ext);decoded=folder/('decoded-'+ext+'.wav')
            subprocess.run([ffmpeg,'-v','error','-nostdin','-i',str(ref),'-c:a',codec,'-b:a','128k',str(encoded)],check=True)
            subprocess.run([ffmpeg,'-v','error','-nostdin','-i',str(encoded),'-c:a','pcm_f32le',str(decoded)],check=True)
            wave,sr=sf.read(decoded,always_2d=True)
            assert sr==44100 and len(wave)>=FRAMES
            generated.append((ext+'-128kbps',wave[:FRAMES]))
        assert len(generated)==14
        for name,wave in generated:
            target=folder/(name+'.wav')
            write(folder/(name+'-render-intent.json'),dict(source_id=source,condition=name,seed=seed,
                reference_sha256=sha(ref),protocol='v20c controlled sensitivity'))
            sf.write(target,np.clip(wave,-1,1),44100,subtype='PCM_16')
            values=all_metrics(engine,extra,target,ref,[])
            record=dict(source_id=source,row=name,scores=values,audio_sha256=sha(target),
                clean_sha256=sha(ref),out_of_range_fraction=float(np.mean(np.abs(wave)>1)),
                official_split='train')
            write(folder/(name+'.json'),record);records.append(record)
            print(json.dumps(dict(completed=len(records),expected=len(grouped)*14)),flush=True)
    write(out/'result.json',dict(status='COMPLETE',sources=len(grouped),rows=records,
        imported_metric_results=imported,imported_extra_results=extra_imported,
        expected=len(grouped)*14,wall_s=time.monotonic()-start))
