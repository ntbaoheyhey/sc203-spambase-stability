"""Phase B CPU metrics, immutable audio requests and unchanged scalar recipes."""
import ast
import gc
import hashlib
import importlib.metadata as md
import json
import os
from pathlib import Path
import re
import sys
import time
import types
import urllib.request
import numpy as np
import torch
import torch.nn.functional as F
import librosa
import soundfile as sf

FRAMES = 1320960
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''): h.update(b)
    return h.hexdigest()

def write(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x') as f: json.dump(value,f,indent=2,allow_nan=False)

def definitions(source,names,namespace):
    nodes=[n for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and (names is None or n.name in names)]
    if names is not None: assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'pinned-source','exec'),namespace)

def checkpoint(pin):
    dest=Path('/kaggle/temp/v20-metric-models')/pin['sha256'];dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists():
        url='https://huggingface.co/'+pin['repo']+'/resolve/'+pin['revision']+'/'+pin['filename']
        partial=dest.with_suffix('.partial')
        with urllib.request.urlopen(url,timeout=120) as r,partial.open('xb') as f:
            while True:
                b=r.read(8*1024*1024)
                if not b: break
                f.write(b)
        assert sha(partial)==pin['sha256']
        partial.replace(dest)
    assert sha(dest)==pin['sha256']
    return dest

def load_pq(path):
    from audiobox_aesthetics.infer import AesPredictor,AXES_NAME
    from audiobox_aesthetics.model.aes import AesMultiOutput,Normalize
    ckpt=torch.load(path,map_location='cpu',weights_only=False)
    keys=['proj_num_layer','proj_ln','proj_act_fn','proj_dropout','nth_layer','use_weighted_layer_sum','precision','normalize_embed','output_dim']
    model=AesMultiOutput(**{k:ckpt['model_cfg'][k] for k in keys},target_transform=ckpt['target_transform'])
    model.load_state_dict({re.sub('^model.','',k):v for k,v in ckpt['state_dict'].items()},strict=True)
    model.to('cpu').eval().requires_grad_(False)
    assert model.precision==torch.float32 and not model.enable_autocast
    predictor=object.__new__(AesPredictor);predictor.device=torch.device('cpu');predictor.model=model
    predictor.sample_rate=16000;predictor.data_col='path'
    predictor.target_transform={axis:Normalize(**{k:model.target_transform[axis][k] for k in ['mean','std']}) for axis in AXES_NAME}
    del ckpt;gc.collect()
    return predictor

def load_clap(path):
    root=Path(md.distribution('laion-clap').locate_file('laion_clap/clap_module'))
    pkg=types.ModuleType('v20_clap');pkg.__path__=[];sys.modules[pkg.__name__]=pkg
    utils=types.ModuleType('v20_clap.utils');utils.__dict__.update(torch=torch,np=np)
    definitions((root/'utils.py').read_text(),['do_mixup','interpolate'],utils.__dict__);sys.modules[utils.__name__]=utils
    for name in ['feature_fusion','htsat']:
        module=types.ModuleType('v20_clap.'+name);module.__package__='v20_clap';sys.modules[module.__name__]=module
        exec(compile((root/(name+'.py')).read_text(),'pinned-clap-'+name,'exec'),module.__dict__)
    cfg=json.loads((root/'model_configs/HTSAT-base.json').read_text())
    branch=module.create_htsat_model(types.SimpleNamespace(**cfg['audio_cfg']),enable_fusion=False)
    state=torch.load(path,map_location='cpu',weights_only=False)
    if 'state_dict' in state: state=state['state_dict']
    state={k.removeprefix('module.'):v for k,v in state.items()}
    bs={k.removeprefix('audio_branch.'):v for k,v in state.items() if k.startswith('audio_branch.')}
    ps={k.removeprefix('audio_projection.'):v for k,v in state.items() if k.startswith('audio_projection.')}
    assert set(ps)=={'0.weight','0.bias','2.weight','2.bias'}
    projection=torch.nn.Sequential(torch.nn.Linear(ps['0.weight'].shape[1],ps['0.weight'].shape[0]),torch.nn.ReLU(),torch.nn.Linear(ps['2.weight'].shape[1],ps['2.weight'].shape[0]))
    branch.load_state_dict(bs,strict=True);projection.load_state_dict(ps,strict=True)
    branch.eval().requires_grad_(False);projection.eval().requires_grad_(False)
    del state,bs,ps;gc.collect()
    def score(wave):
        mono=librosa.resample(wave.astype(np.float32).mean(1),orig_sr=44100,target_sr=48000,res_type='soxr_hq')
        crops=np.zeros((3,480000),dtype=np.float32)
        for i in range(3):
            x=mono[i*480000:(i+1)*480000];crops[i,:len(x)]=x
        q=((np.clip(crops,-1,1)*32767).astype(np.int16)/32767.).astype(np.float32)
        with torch.inference_mode(): v=F.normalize(projection(branch({'waveform':torch.from_numpy(q)},device='cpu')['embedding']),dim=-1).numpy().astype(np.float64)
        return (v/np.linalg.norm(v,axis=1,keepdims=True)).mean(0).tolist()
    return score

class Metrics:
    def __init__(self,spec,learned=True):
        from scipy.signal import stft
        from scipy.spatial.distance import cosine,euclidean
        from skimage.metrics import structural_similarity as ssim
        self.spec=spec
        self.ns=dict(np=np,librosa=librosa,sf=sf,stft=stft,cosine=cosine,euclidean=euclidean,ssim=ssim,structural_similarity=ssim,SR=44100,sr=44100,fs=44100)
        for filename in ('evaluate_control_multiple_degs_mass.py','extract_kl_ssim_mass.py'):
            definitions(Path(filename).read_text(),None,self.ns)
        definitions(Path('upstream_runtime.py').read_text(),['logmel','attributes','scalar'],self.ns)
        self.ns['CONTROL']=self.ns;self.ns['MEL']=self.ns
        definitions(Path('paired_metrics.py').read_text(),['paired_metrics'],self.ns)
        # This legacy supplementary function also computes an unused SSIM.
        # Preserve it exactly and provide its unchanged helper.
        definitions(Path('refine_metrics.py').read_text(),['mel_ssim'],self.ns)
        self.pq=self.clap=None
        if learned:
            pins=spec['metric_pins']
            self.pq=load_pq(checkpoint(next(p for p in pins if 'audiobox' in p['repo'])))
            self.clap=load_clap(checkpoint(next(p for p in pins if 'clap' in p['repo'])))
        self.cache=Path('metrics');self.cache.mkdir(exist_ok=True)
        self.binding=hashlib.sha256(json.dumps(dict(runtime=json.loads(Path('runtime-lock.json').read_text()),sources={p:sha(p) for p in spec['metric_sources']}),sort_keys=True).encode()).hexdigest()
        write('metric-setup.json',dict(status='PASS',binding=self.binding,learned=learned,metric_calls=0))

    def score(self,path,clean,attrs,kind):
        request=dict(audio=sha(path),clean=sha(clean) if clean else None,attributes=list(attrs),kind=kind,runtime=self.binding)
        key=hashlib.sha256(json.dumps(request,sort_keys=True).encode()).hexdigest()
        folder=self.cache/key;folder.mkdir(exist_ok=True)
        result=folder/'result.json'
        if result.exists():
            r=json.loads(result.read_text());assert r['request']==request
            return r['value']
        assert not (folder/'intent.json').exists(),'Unsealed metric intent; no automatic repeat'
        wave,sr=sf.read(path,always_2d=True,dtype='float64');assert sr==44100 and wave.shape==(FRAMES,2)
        ref=None
        if clean:
            ref,sr=sf.read(clean,always_2d=True,dtype='float64');assert sr==44100 and ref.shape==wave.shape
        write(folder/'intent.json',request);start=time.monotonic()
        if kind=='cheap':
            value=self.ns['scalar'](wave,ref,attrs)
            pair=self.ns['paired_metrics'](wave.T,ref.T)
            value.update({k:pair[k] for k in ('lsd','mr_stft')})
            value['rms']=float(np.sqrt(np.mean(wave**2)))
            # Standard deviation in dB is invariant to a constant loudness shift.
            import pyloudnorm as pyln
            meter=pyln.Meter(44100)
            loud=meter.integrated_loudness(wave);target_loud=meter.integrated_loudness(ref)
            if np.isfinite(loud) and np.isfinite(target_loud):
                normalized=wave*10**((target_loud-loud)/20)
                frames=normalized[:len(normalized)//2048*2048].reshape(-1,2048,2)
                env=np.sqrt(np.mean(frames**2,axis=(1,2)))
                value['secondary_dynamics_db_std']=float(np.std(20*np.log10(np.maximum(env,1e-12))))
            else: value['secondary_dynamics_db_std']=None
        elif kind=='pq':
            assert self.pq is not None
            value=float(self.pq.forward([dict(path=str(path))])[0]['PQ'])
        elif kind=='clap':
            assert self.clap is not None
            value=self.clap(wave)
        else: raise ValueError(kind)
        write(result,dict(request=request,value=value,seconds=time.monotonic()-start))
        write(folder/'complete.json',dict(result_sha256=sha(result)))
        return value
