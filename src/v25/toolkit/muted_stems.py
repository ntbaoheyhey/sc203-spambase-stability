"""Instrument attenuation after re-separation; no oracle candidate stem scores."""
import hashlib
import json
import os
from pathlib import Path
import shutil


def levels(stems, mixture):
    import numpy as np
    result={};mix_rms=float(np.sqrt(np.mean(mixture**2)));hop=4410
    frames=len(mixture)//hop
    mix_frames=np.sqrt(np.mean(mixture[:frames*hop].reshape(frames,hop,2)**2,axis=(1,2)))
    for name,wave in stems.items():
        rms=float(np.sqrt(np.mean(wave**2)))
        frame=np.sqrt(np.mean(wave[:frames*hop].reshape(frames,hop,2)**2,axis=(1,2)))
        rel=float(20*np.log10(max(rms,1e-12)/max(mix_rms,1e-12)))
        active=float(np.mean((mix_frames>1e-8)&(frame>=.1*mix_frames)))
        result[name]=dict(rms=rms,relative_db=rel,active_fraction=active,
            eligible=bool(mix_rms>1e-8 and rel>=-30 and active>=.05))
    return result


def compare_levels(candidate, reference, eligible):
    import numpy as np
    active=[name for name,row in eligible.items() if row['eligible']]
    instruments=[name for name in active if name!='vocals']
    drops={name:float(20*np.log10(max(reference[name]['rms'],1e-12)/max(candidate[name]['rms'],1e-12))) for name in active}
    if len(active)<2 or not instruments:
        return dict(available=False,score=None,reason='fewer_than_two_active_stems_or_no_instrument',drops_db=drops)
    global_drop=float(np.median(list(drops.values())))
    winner=max(instruments,key=lambda name:(drops[name]-global_drop,name))
    return dict(available=True,score=max(0.,drops[winner]-global_drop),drops_db=drops,
        global_drop_db=global_drop,target=winner,absolute_drop_db=drops[winner],effect_at_least_3db=bool(drops[winner]>=3))


class MutedEar:
    def __init__(self,pins,out):
        assert Path('/kaggle/input').exists()
        from stems import StemCache,sha
        os.environ['TORCH_HOME']='/kaggle/working/muted-demucs-cache'
        dest=Path(os.environ['TORCH_HOME'])/'hub/checkpoints';dest.mkdir(parents=True,exist_ok=True)
        for pin in pins:
            paths=[p for p in Path('/kaggle/input').rglob(pin['file']) if sha(p)==pin['sha256']]
            assert paths,'Missing pinned HTDemucs checkpoint'
            shutil.copyfile(paths[0],dest/pin['file'])
        self.separator=StemCache(out/'stem-cache',device='cuda:0')
        self.cache={};self.eligibility=None;self.target=None

    def separate(self,wave):
        import numpy as np
        import torch
        from demucs.apply import apply_model
        x=torch.from_numpy(np.ascontiguousarray(wave.T,dtype=np.float32))
        mono=x.mean(0);mean,std=mono.mean(),mono.std().clamp_min(1e-8)
        with torch.inference_mode():
            result=apply_model(self.separator.model,((x-mean)/std)[None].to('cuda:0'),device='cuda:0',
                shifts=0,split=True,overlap=.25,progress=False,num_workers=0)[0].cpu()*std+mean
        return {name:result[i].numpy().T.astype(np.float64) for i,name in enumerate(self.separator.model.sources)}

    def begin_source(self,clean):
        self.cache.clear();stems=self.separate(clean)
        self.eligibility=levels(stems,clean)
        candidates=[name for name,row in self.eligibility.items() if name!='vocals' and row['eligible']]
        self.target=max(candidates,key=lambda n:(self.eligibility[n]['rms'],n)) if candidates else None

    def inject(self,wave,level):
        if self.target is None:return None
        stems=self.separate(wave)
        return wave+(10**(-[3.,6.,12.][level]/20)-1)*stems[self.target]

    def compare(self,candidate,reference,order):
        import numpy as np
        import pyloudnorm as pyln
        key=(order,hashlib.sha256(np.ascontiguousarray(reference).tobytes()).hexdigest())
        if key not in self.cache:self.cache[key]=self.separate(reference)
        a,b=self.separate(candidate),self.cache[key]
        report=compare_levels(levels(a,candidate),levels(b,reference),self.eligibility)
        meter=pyln.Meter(44100)
        report['lufs_deltas']={}
        for name,row in self.eligibility.items():
            if row['eligible']:
                delta=meter.integrated_loudness(a[name])-meter.integrated_loudness(b[name])
                report['lufs_deltas'][name]=float(delta) if np.isfinite(delta) else None
        report['injection_target_locked_from_C']=self.target
        report['C_activity']=self.eligibility
        return report
