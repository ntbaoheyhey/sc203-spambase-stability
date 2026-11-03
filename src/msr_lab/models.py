"""Narrow adapters around the authors' architectures; no training-code imports."""
from collections import OrderedDict
import importlib.util
import sys
import numpy as np
import torch
import yaml
from .common import ROOT, SR, STEMS, match_length
from .download import fetch, hf_url
from .runlog import resolve_config

XLANCE_REV = 'main'  # Replaced with resolved pinned revision by setup script.
UFORMER_REV = 'ae66d47313592d1c1e1d1ff8c977dcae5a037e6a'

def overlap_add(forward, x, chunk=None, hop=None, *, audio_config=None):
    """Context padding + positive Hann weights; handles <chunk and arbitrary length."""
    cfg = resolve_config({'audio': audio_config or {}})['audio']
    chunk = int(cfg['chunk_seconds'] * cfg['sample_rate']) if chunk is None else chunk
    hop = max(1, int(chunk * (1 - cfg['overlap']))) if hop is None else hop
    if x.ndim!=2 or x.shape[0]!=2 or x.shape[-1]<1: raise ValueError('Expected nonempty stereo audio')
    if not 0<hop<=chunk: raise ValueError('Require 0 < hop <= chunk')
    length=x.shape[-1]; left=chunk//2
    padded=np.pad(x,((0,0),(left,chunk)),mode='constant')
    starts=list(range(0,padded.shape[-1]-chunk+1,hop))
    if starts[-1]+chunk<padded.shape[-1]: starts.append(padded.shape[-1]-chunk)
    out=np.zeros_like(padded,dtype=np.float32);norm=np.zeros(padded.shape[-1],dtype=np.float32)
    window=np.maximum(np.hanning(chunk).astype(np.float32),cfg['ola_window_floor'])
    for start in starts:
        y=forward(np.ascontiguousarray(padded[:,start:start+chunk]))
        y=match_length(y,chunk)
        if not np.isfinite(y).all(): raise FloatingPointError('Non-finite model output')
        out[:,start:start+chunk]+=y*window;norm[start:start+chunk]+=window
    if (norm[left:left+length]<=0).any(): raise RuntimeError('Uncovered overlap-add samples')
    return (out/np.maximum(norm,cfg['ola_norm_epsilon']))[:,left:left+length]

class ModelStore:
    def __init__(self,device=None,chunk_seconds=None,cache_size=None,amp=None,offline=None,*,audio_config=None):
        self.audio_config = resolve_config({'audio': audio_config or {}})['audio']
        explicit = dict(device=device, chunk_seconds=chunk_seconds, cache_size=cache_size, amp=amp, offline=offline)
        self.audio_config.update({key: value for key, value in explicit.items() if value is not None})
        self.audio_config = resolve_config({'audio': self.audio_config})['audio']
        device, chunk_seconds, cache_size, amp, offline = (self.audio_config[key] for key in explicit)
        if device not in ['cpu','cuda']: raise ValueError('Use cpu or cuda; MPS complex STFT is not supported by this runner')
        if device=='cuda' and not torch.cuda.is_available(): raise RuntimeError('CUDA GPU is not available')
        self.device=device;self.chunk=int(chunk_seconds*self.audio_config['sample_rate']);self.cache=OrderedDict()
        self.cache_size=cache_size;self.amp=amp;self.offline=offline
        pins=ROOT/'configs/artifact_pins.json'
        self.pins=__import__('json').loads(pins.read_text()) if pins.exists() else {}

    def checkpoint(self, url, path):
        if self.offline:
            if not path.is_file() or not path.stat().st_size:
                raise FileNotFoundError('Offline study requires all pre-verified checkpoints')
            return path
        return fetch(url, path)

    def load(self,name):
        if name in self.cache:
            self.cache.move_to_end(name);return self.cache[name]
        # Evict BEFORE creating the next GPU model.
        while len(self.cache)>=self.cache_size:
            _,old=self.cache.popitem(last=False);del old
            if self.device=='cuda': torch.cuda.empty_cache()
        if name.startswith('uformer_'):
            ckpt=name.removeprefix('uformer_')
            spec=importlib.util.spec_from_file_location('msr_original_uformer',ROOT/'third_party/music-source-restoration/model.py')
            module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
            class FixedUFormer(module.UFormer):
                def unpad_tensor(self,x,pad_t):
                    x=torch.nn.functional.pad(x,(0,1))
                    return x[:,:,:-pad_t,:] if pad_t else x
            model=FixedUFormer(module.UFormerConfig())
            path=self.checkpoint(hf_url('yongyizang/MSR_UFormers',UFORMER_REV,'checkpoints/'+ckpt+'.pth'),ROOT/'checkpoints'/(name+'.pth'))
        else:
            vendor=ROOT/'third_party/xlance-msr';sys.path.insert(0,str(vendor)) if str(vendor) not in sys.path else None
            cfg=yaml.load((vendor/'configs'/f'{name}.yaml').read_text(),Loader=yaml.FullLoader)
            params=dict(cfg['model']['params'])
            if cfg['model']['name']=='BSRoFormer':
                from models.bs_roformer.bs_roformer import BSRoformer
                model=BSRoformer(**params)
            elif cfg['model']['name']=='MelBandRoformer':
                from models.bs_roformer.mel_band_roformer import MelBandRoformer
                model=MelBandRoformer(**params)
            else: raise ValueError(cfg['model']['name'])
            path=self.checkpoint(hf_url('chenxie95/xlance-msr-ckpt',self.pins.get('xlance_checkpoint_revision',XLANCE_REV),name+'.pth'),ROOT/'checkpoints'/f'{name}.pth')
        state=torch.load(path,map_location='cpu',weights_only=True)
        model.load_state_dict(state,strict=True);del state
        # Upstream can force flash-only attention on Ampere. FP32 needs a math fallback.
        # This does not alter weights; CUDA execution still requires validation on the user's GPU.
        for module in model.modules():
            cfg=getattr(module,'cuda_config',None)
            if cfg is not None and hasattr(cfg,'_replace'):
                module.cuda_config=cfg._replace(enable_math=True,enable_mem_efficient=True)
        model=model.to(self.device).eval();self.cache[name]=model
        return model

    def run(self,name,x):
        model=self.load(name)
        def forward(segment):
            with torch.inference_mode(),torch.autocast(device_type=self.device,dtype=torch.float16,enabled=self.amp and self.device=='cuda'):
                y=model(torch.from_numpy(segment[None]).to(self.device))
            return y[0].float().cpu().numpy()
        return overlap_add(forward,x,self.chunk,audio_config=self.audio_config)

    def separator(self,stem,x):
        for name in STEMS[stem][1]: x=self.run(name,x)
        return x

def dereverb_with_guard(store,x,*,event_callback=None):
    cfg = getattr(store, 'audio_config', resolve_config()['audio'])
    restored=store.run('dereverb',x)
    drop=20*np.log10((np.sqrt(np.mean(x.astype('float64')**2))+cfg['guard_epsilon'])/
                    (np.sqrt(np.mean(restored.astype('float64')**2))+cfg['guard_epsilon']))
    activated = bool(drop > cfg['guard_drop_db'])
    if event_callback:
        event_callback({'guard_activated': activated, 'drop_db': float(drop),
                        'guard_drop_db': cfg['guard_drop_db'], 'epsilon': cfg['guard_epsilon']})
    return (x if activated else restored),activated
