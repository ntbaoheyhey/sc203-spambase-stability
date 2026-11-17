"""K7 waveform interventions; preserve pinned model, Euler grid and carry length."""
import math
from pathlib import Path


def true_starts(length,overlap_frames,chunk_frames=1323000):
    assert Path('/kaggle/input').exists()
    assert length>0 and 0<overlap_frames<chunk_frames
    starts=[]
    for start in range(0,length,chunk_frames-overlap_frames):
        starts.append(start)
        if start+chunk_frames>=length:break
    return starts


def equal_power_stitch(chunks,starts,length):
    assert Path('/kaggle/input').exists()
    import torch
    assert len(chunks)==len(starts)>0 and starts[0]==0 and starts==sorted(set(starts))
    assert all(w.ndim==3 and w.shape[:2]==chunks[0].shape[:2] for w in chunks)
    final=torch.zeros((*chunks[0].shape[:-1],length),dtype=chunks[0].dtype,device=chunks[0].device)
    norm=torch.zeros(length,dtype=final.dtype,device=final.device)
    for i,(wave,start) in enumerate(zip(chunks,starts)):
        stop=min(start+wave.shape[-1],length)
        if stop<=start:continue
        weight=torch.ones(stop-start,dtype=wave.dtype,device=wave.device)
        if i:
            size=max(0,min(starts[i-1]+chunks[i-1].shape[-1],stop)-start)
            if size:
                assert size>=2
                fade=torch.sin(torch.linspace(0.,math.pi/2,size,dtype=wave.dtype,device=wave.device))
                fade[0]=0.;fade[-1]=1.;weight[:size]*=fade
        if i+1<len(chunks):
            size=max(0,stop-max(starts[i+1],start))
            if size:
                assert size>=2
                fade=torch.cos(torch.linspace(0.,math.pi/2,size,dtype=wave.dtype,device=wave.device))
                fade[0]=1.;fade[-1]=0.;weight[-size:]*=fade
        final[...,start:stop]+=wave[...,:stop-start]*weight
        norm[start:stop]+=weight.square()
    covered=norm>0;final[...,covered]/=norm[covered].sqrt()
    return final


def infer_geometry(engine,audio,item,config,variant,chunk_directory=None):
    assert Path('/kaggle/input').exists()
    import core
    assert variant in ['L10','L5','L15','N10']
    assert config.skip_redundant and config.stitch=='fix' and config.steps==10 and config.guidance==1
    assert config.solver=='Euler' and not config.amp and not config.vae_fp16 and config.vae_mode=='mode'
    assert not getattr(core,'_v26_k7_active',False)
    engine.load();original_starts=core.chunk_starts;original_flow=engine.model.inference_flow
    overlap_s={'L10':10,'L5':5,'L15':15,'N10':10}[variant]
    expected=true_starts(audio.shape[-1],overlap_s*44100)
    calls=0
    def starts(length,skip_redundant=True):
        assert skip_redundant
        return true_starts(length,overlap_s*44100)
    def no_carry(*args,**kwargs):
        nonlocal calls
        calls+=1;kwargs['audiocond_latents']=None
        return original_flow(*args,**kwargs)
    core._v26_k7_active=True
    try:
        core.chunk_starts=starts
        if variant=='N10':engine.model.inference_flow=no_carry
        wave,record=engine.infer(audio,item,config,chunk_directory)
    finally:
        core.chunk_starts=original_starts;engine.model.inference_flow=original_flow
        del core._v26_k7_active
    assert record['starts']==expected and record['n_chunks']==len(expected)
    assert core.OVERLAP==441000 and core.CHUNK==1323000
    if variant=='N10':assert calls==len(expected)
    record.update(variant=variant,overlap_s=overlap_s,carry_enabled=variant!='N10',
        carry_encode_frames=441000,carry_encode_overhead_retained_when_off=variant=='N10',
        method_restored=engine.model.inference_flow==original_flow,geometry_restored=core.chunk_starts==original_starts)
    return wave,record
