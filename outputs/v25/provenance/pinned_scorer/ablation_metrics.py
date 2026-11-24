"""Extra descriptive metrics with sealed requests, unchanged official scalars."""
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time
import librosa
import numpy as np
import soundfile as sf
from codec_worker import lag_pair
from metric_runtime import FRAMES, sha, write


def request_key(request):
    return hashlib.sha256(json.dumps(request,sort_keys=True).encode()).hexdigest()


def sealed(root,request,calculate):
    folder=Path(root)/request_key(request);folder.mkdir(parents=True,exist_ok=True)
    result=folder/'result.json'
    if result.exists():
        assert sha(result)==json.loads((folder/'complete.json').read_text())['result_sha256']
        data=json.loads(result.read_text())
        assert json.loads((folder/'intent.json').read_text())==request
        if 'request' in data:
            assert data['request']==request
            return data['value']
        # The already-running codec worker seals the same alignment recipe
        # directly, without an envelope. Reuse it without recomputation.
        assert request['metric']=='lag-aligned-ssim'
        assert {'aligned_ssim','lag_samples','frames'}<=set(data)
        return data
    assert not (folder/'intent.json').exists(),'Unsealed extra metric intent'
    write(folder/'intent.json',request)
    value=calculate(folder)
    write(result,dict(request=request,value=value))
    write(folder/'complete.json',dict(result_sha256=sha(result)))
    return value


def import_extra():
    count=0
    for name in ('alignment-metrics','visqol-metrics'):
        for p in Path('/kaggle/input').rglob(name+'/*/result.json'):
            assert sha(p)==json.loads(p.with_name('complete.json').read_text())['result_sha256']
            target=Path(name)/p.parent.name;target.mkdir(parents=True,exist_ok=True)
            for filename in ('intent.json','result.json','complete.json'):
                src=p.parent/filename;dest=target/filename
                if dest.exists():assert sha(src)==sha(dest)
                else:shutil.copyfile(src,dest)
            count+=1
    return count


def latent_distance(a,b):
    assert a.shape==b.shape and np.isfinite(a).all() and np.isfinite(b).all()
    a=a.astype(np.float64).ravel();b=b.astype(np.float64).ravel()
    norm=float(np.linalg.norm(a-b));den=float(np.linalg.norm(b))
    both=float(np.linalg.norm(a)*den)
    return dict(l2=norm,relative_l2=norm/den if den else None,
        cosine_distance=float(1-np.dot(a,b)/both) if both else None)


class Extras:
    def __init__(self,engine,spec):
        self.engine=engine;pin=spec['visqol']
        builds=[]
        for p in Path('/kaggle/input').rglob('visqol-build/result.json'):
            r=json.loads(p.read_text())
            if r['status']=='PASS' and r['source_commit']==pin['source_commit']:
                assert sha(p.parent/'visqol')==pin['binary_sha256']==r['binary_sha256']
                assert sha(p.parent/'libsvm_nu_svr_model.txt')==pin['model_sha256']==r['model_sha256']
                builds.append(p.parent)
        assert len(builds)==1
        target=Path('/kaggle/temp/v20-visqol');target.mkdir(exist_ok=True)
        self.binary=target/'visqol';shutil.copy2(builds[0]/'visqol',self.binary);self.binary.chmod(0o755)
        self.model=builds[0]/'libsvm_nu_svr_model.txt';self.pin=pin

    def aligned(self,a,b):
        request=dict(audio=sha(a),reference=sha(b),metric='lag-aligned-ssim',
            lag_limit=2048,method='maximum-stereo-summed-cross-correlation',runtime=self.engine.binding)
        def calc(folder):
            wave,sr=sf.read(a,always_2d=True);ref,srr=sf.read(b,always_2d=True)
            assert sr==srr==44100 and wave.shape==ref.shape==(FRAMES,2)
            aa,bb,lag=lag_pair(wave,ref)
            return dict(aligned_ssim=self.engine.ns['scalar'](aa,bb,[])['ssim'],
                lag_samples=lag,frames=len(aa),lag_shared_across_channels=True,official_metric_changed=False)
        return sealed('alignment-metrics',request,calc)

    def visqol(self,a,b):
        request=dict(audio=sha(a),reference=sha(b),metric='ViSQOLAudio-3.3.3',
            build=self.pin,runtime=self.engine.binding,sample_rate=48000,
            resample='soxr_hq',mixdown='stereo mean',transport='PCM16 clamped',
            support='three disjoint equal crops covering all 1320960 frames; arithmetic MOS mean')
        def calc(folder):
            wave,sr=sf.read(a,always_2d=True);ref,srr=sf.read(b,always_2d=True)
            assert sr==srr==44100 and wave.shape==ref.shape==(FRAMES,2)
            pairs=[];clipping=[]
            for i,(x,c) in enumerate(zip(np.array_split(wave,3),np.array_split(ref,3))):
                paths=[]
                for label,z in (('reference',c),('degraded',x)):
                    y=librosa.resample(z.mean(1),orig_sr=44100,target_sr=48000,res_type='soxr_hq')
                    clipping.append(float(np.mean(np.abs(y)>1)))
                    path=folder/(str(i)+'-'+label+'.wav')
                    sf.write(path,np.clip(y,-1,1),48000,subtype='PCM_16');paths.append(path)
                pairs.append(paths)
            with (folder/'pairs.csv').open('w') as f:
                w=csv.writer(f);w.writerow(['reference','degraded']);w.writerows(pairs)
            done=subprocess.run([str(self.binary),'--batch_input_csv',str(folder/'pairs.csv'),
                '--results_csv',str(folder/'scores.csv'),'--similarity_to_quality_model',str(self.model)],
                text=True,capture_output=True,check=True)
            rows=list(csv.DictReader((folder/'scores.csv').open()))
            scores=[float(r['moslqo']) for r in rows]
            assert len(scores)==3 and np.isfinite(scores).all()
            return dict(value=float(np.mean(scores)),crops=scores,resampled_clipping_fractions=clipping)
        return sealed('visqol-metrics',request,calc)


def all_metrics(engine,extra,path,clean,attrs):
    values=dict(engine.score(path,clean,attrs,'cheap'))
    values['pq']=engine.score(path,None,[],'pq')
    values['clap']=engine.score(path,None,[],'clap')
    values['visqol']=extra.visqol(path,clean)
    values['alignment']=extra.aligned(path,clean)
    return values
