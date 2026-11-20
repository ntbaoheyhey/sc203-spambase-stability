"""Prompt-routed DSP projection; fit uses V/S only, never clean references."""
import math
import time
import numpy as np
import torch
import torch.nn.functional as F

EQ=set('airy boom bright clarity dark mud warm vocal mic xband'.split())
NONINVERTIBLE=set('small big mix real clip'.split())
ALL=EQ|NONINVERTIBLE|{'volume','comp','punch','stereo'}
FREQUENCIES=(80,250,750,2200,6500,14000)
SR=44100

def route(labels):
    labels=set(labels)
    assert labels and labels<=ALL
    if labels&NONINVERTIBLE:return ('S',)
    return tuple(x for x,active in [('eq',bool(labels&EQ)),('dynamics',bool(labels&{'comp','punch'})),('width','stereo' in labels),('gain',True)] if active)

class Chain(torch.nn.Module):
    def __init__(self,labels):
        super().__init__();self.blocks=route(labels)
        assert self.blocks!=('S',)
        self.gain=torch.nn.Parameter(torch.zeros(()))
        if 'eq' in self.blocks:self.eq=torch.nn.Parameter(torch.zeros(6))
        if 'dynamics' in self.blocks:
            self.threshold=torch.nn.Parameter(torch.tensor(-24.))
            self.slope=torch.nn.Parameter(torch.zeros(()))
        if 'width' in self.blocks:self.width=torch.nn.Parameter(torch.zeros(()))
        self._grids={}

    def eq_response(self,n):
        if n not in self._grids:
            omega=2*math.pi*torch.arange(n//2+1)/n
            self._grids[n]=torch.exp(-1j*omega)
        z=self._grids[n];response=torch.ones_like(z)
        gains=24*torch.tanh(self.eq/24)
        for i,frequency in enumerate(FREQUENCIES):
            w=2*math.pi*frequency/SR
            alpha=math.sin(w)/(2*.7071);a=10**(gains[i]/40);cos=math.cos(w)
            numerator=(1+alpha*a)-2*cos*z+(1-alpha*a)*z*z
            denominator=(1+alpha/a)-2*cos*z+(1-alpha/a)*z*z
            response=response*numerator/denominator
        return response

    def forward(self,wave):
        # batch x stereo x frames. Zero-padding avoids circular wrap in EQ.
        y=wave
        if 'eq' in self.blocks:
            n=1<<(2*y.shape[-1]-1).bit_length()
            y=torch.fft.irfft(torch.fft.rfft(y,n=n)*self.eq_response(n),n=n)[...,:wave.shape[-1]]
        if 'dynamics' in self.blocks:
            power=y.square().mean(1,keepdim=True)
            envelope=F.avg_pool1d(F.pad(power,(512,512),mode='reflect'),1024,256)
            db=10*torch.log10(envelope+1e-10)
            threshold=-60+60*torch.sigmoid((self.threshold+30)/15)
            slope=torch.exp(math.log(4)*torch.tanh(self.slope))
            change=(slope-1)*F.softplus((db-threshold)/3)*3
            # Numerical gain bound for the dynamics block, independent of gain.
            change=40*torch.tanh(change/40)
            change=F.interpolate(change,size=y.shape[-1],mode='linear',align_corners=False)
            y=y*10**(change/20)
        if 'width' in self.blocks:
            mid=(y[:,0]+y[:,1])/2;side=(y[:,0]-y[:,1])/2
            width=torch.exp(math.log(4)*torch.tanh(self.width))
            y=torch.stack([mid+width*side,mid-width*side],dim=1)
        return y*torch.exp(self.gain) # Broadband gain has no ratio clamp.

def segments(wave):
    # Fixed input-independent windows: first, middle and last two seconds.
    n=2*SR;last=wave.shape[-1]-n
    assert last>=0
    return torch.stack([wave[...,i:i+n] for i in (0,last//2,last)])

class Objective:
    def __init__(self,target,loudness_weight,envelope_weight):
        self.weights=loudness_weight,envelope_weight
        self.windows={n:torch.hann_window(n) for n in (512,1024,2048)}
        self.target=self.features(target)
    def features(self,wave):
        flat=wave.reshape(-1,wave.shape[-1]);spectra=[]
        for n,w in self.windows.items():
            spec=torch.stft(flat,n_fft=n,hop_length=n//4,window=w,return_complex=True)
            spectra.append(torch.log(spec.abs()+1e-5))
        loud=torch.log(wave.square().mean(-1)+1e-8)
        envelope=F.avg_pool1d(flat[:,None].square(),2048,1024)
        return spectra,loud,torch.log(envelope+1e-8)
    def __call__(self,wave):
        spec,loud,env=self.features(wave);ts,tl,te=self.target
        return sum((a-b).abs().mean() for a,b in zip(spec,ts))/3+self.weights[0]*(loud-tl).square().mean()+self.weights[1]*(env-te).square().mean()

def fit_apply(x,v,s,labels,steps=40,loudness_weight=.1,envelope_weight=.1):
    started=time.monotonic();blocks=route(labels)
    assert x.shape==v.shape==s.shape and x.ndim==2 and x.shape[1]==2
    assert np.isfinite(x).all() and np.isfinite(v).all() and np.isfinite(s).all()
    if blocks==('S',):return s.copy(),dict(route='S',seconds=time.monotonic()-started,fitted=False)
    torch.manual_seed(0)
    chain=Chain(labels)
    vt=segments(torch.tensor(v.T.copy(),dtype=torch.float32))
    st=segments(torch.tensor(s.T.copy(),dtype=torch.float32))
    objective=Objective(st,loudness_weight,envelope_weight)
    opt=torch.optim.Adam(chain.parameters(),lr=.05)
    with torch.no_grad():initial=float(objective(chain(vt)))
    losses=[]
    for _ in range(steps):
        opt.zero_grad();loss=objective(chain(vt))
        if not torch.isfinite(loss):raise FloatingPointError('Nonfinite fit objective')
        loss.backward()
        if not all(p.grad is not None and torch.isfinite(p.grad).all() for p in chain.parameters()):raise FloatingPointError('Nonfinite gradient')
        opt.step();losses.append(float(loss.detach()))
    with torch.no_grad():
        final=float(objective(chain(vt)))
        output=chain(torch.tensor(x.T.copy(),dtype=torch.float32)[None])[0].T.numpy()
    assert np.isfinite(output).all()
    tolerance=1e-7
    rec=dict(route=list(blocks),fitted=True,steps=steps,initial_loss=initial,final_loss=final,
        converged=bool(final<initial or (initial<=tolerance and final<=tolerance)),
        seconds=time.monotonic()-started,parameters={n:p.detach().tolist() for n,p in chain.named_parameters()},
        fit_support='fixed first/middle/last two-second V/S windows',clean_accessed=False)
    return output,rec
