"""K2/K3 adapters. Numeric calls are restricted to Kaggle entrypoints."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import time


def ffmpeg_provenance():
    binary=shutil.which('ffmpeg')
    assert binary,'Pinned image has no FFmpeg; no fallback'
    version=subprocess.check_output([binary,'-version'],text=True)
    help_text=subprocess.check_output([binary,'-hide_banner','-h','filter=alimiter'],text=True,stderr=subprocess.STDOUT)
    assert all(k in help_text for k in ['latency','level','attack','release'])
    return dict(path=binary,sha256=hashlib.sha256(Path(binary).read_bytes()).hexdigest(),
                version=version,alimiter_help=help_text)


def policy_numpy(audio,policy,ffmpeg_pin=None):
    assert Path('/kaggle/input').exists(),'Numeric audio work stays on Kaggle'
    import numpy as np
    x=np.asarray(audio,dtype=np.float32)
    assert x.ndim==2 and x.shape[1]==2 and np.isfinite(x).all()
    if policy=='hard':return np.clip(x,-1,1)
    if policy=='peak':return x/max(1.,float(np.max(np.abs(x))))
    assert policy in ['L1','L5'] and ffmpeg_pin is not None
    binary=ffmpeg_pin['path']
    assert hashlib.sha256(Path(binary).read_bytes()).hexdigest()==ffmpeg_pin['sha256']
    attack=1 if policy=='L1' else 5
    filt=f'alimiter=level_in=1:level_out=1:limit=1:attack={attack}:release=50:asc=0:level=0:latency=1'
    args=[binary,'-hide_banner','-loglevel','error','-f','f32le','-ar','44100','-ac','2',
          '-i','pipe:0','-af',filt,'-f','f32le','-acodec','pcm_f32le','pipe:1']
    result=subprocess.run(args,input=x.astype('<f4').tobytes(),capture_output=True,check=True)
    y=np.frombuffer(result.stdout,dtype='<f4').reshape(-1,2).copy()
    assert y.shape==x.shape and np.isfinite(y).all(),'Limiter delay/EOF contract failed'
    assert float(np.max(np.abs(y)))<=1.+1e-6,'Limiter exceeded bound; no hidden corrective clip'
    return y


def range_stats(wave):
    import torch
    assert wave.ndim==3 and wave.shape[:2]==(1,2) and torch.isfinite(wave).all()
    regions={'whole':wave,'carry_tail':wave[...,-441000:]}
    result={}
    for name,x in regions.items():
        excess=torch.clamp(x.abs()-1,min=0)
        result[name]=dict(samples=x.numel(),over_range=int((x.abs()>1).sum()),
                          at_or_above_one=int((x.abs()>=1).sum()),peak=float(x.abs().max()),
                          excess_squared_sum=float((excess*excess).sum()))
    return result


def infer_clamp_policy(engine,audio,item,config,policy,ffmpeg_pin):
    import torch
    assert config.clamp and config.stitch=='fix' and not config.amp and not config.vae_fp16
    engine.load();original=engine.vae32.decode;traces=[];policy_seconds=0.
    def decode(*args,**kwargs):
        nonlocal policy_seconds
        decoded=original(*args,**kwargs)
        wave=decoded.sample.float().cpu()
        before=range_stats(wave)
        begin=time.perf_counter()
        changed=policy_numpy(wave[0].T.numpy(),policy,ffmpeg_pin)
        y=torch.from_numpy(changed.T.copy())[None].to(decoded.sample.device,dtype=decoded.sample.dtype)
        policy_seconds+=time.perf_counter()-begin
        traces.append(dict(chunk=len(traces),raw=before,post_policy=range_stats(y.float().cpu())))
        decoded.sample=y
        return decoded
    engine.vae32.decode=decode
    try:wave,record=engine.infer(audio,item,config)
    finally:engine.vae32.decode=original
    assert len(traces)==record['n_chunks']
    record['policy']=policy;record['policy_s']=policy_seconds;record['raw_decoder_ranges']=traces
    record['runtime_scope']='Engine wall includes decode hook, range diagnostics and limiter invocation'
    return wave,record


def infer_padded(engine,audio,item,config,padding):
    import torch
    import torch.nn.functional as F
    assert audio.shape==(2,1323000) and config.skip_redundant and config.stitch=='fix'
    assert padding in ['none','zero','reflect'] and not config.amp and not config.vae_fp16
    engine.load();original=engine.vae32.encode;old_length=engine.model.audio_seq_len
    assert old_length==645
    engine.model.audio_seq_len=645 if padding=='none' else 646
    traces=[]
    def encode(x,*args,**kwargs):
        assert x.shape==(1,2,1323000) and not traces
        if padding!='none':x=F.pad(x,(0,8),mode='constant' if padding=='zero' else 'reflect')
        encoded=original(x,*args,**kwargs)
        shape=list(encoded.latent_dist.mode().shape)
        assert shape==[1,64,645 if padding=='none' else 646]
        traces.append(dict(input_frames=x.shape[-1],latent_shape=shape,padding=padding))
        return encoded
    engine.vae32.encode=encode
    try:wave,record=engine.infer(audio,item,config)
    finally:
        engine.vae32.encode=original
        engine.model.audio_seq_len=old_length
    assert len(traces)==record['n_chunks']==1
    assert record['decoded_frames']==[1320960 if padding=='none' else 1323008]
    assert wave.shape==(1,2,1323000) and torch.isfinite(wave).all()
    record['pad_trace']=traces;record['padding']=padding
    record['audio_ids_length']=645 if padding=='none' else 646
    record['original_audio_ids_restored']=engine.model.audio_seq_len==old_length
    return wave,record
