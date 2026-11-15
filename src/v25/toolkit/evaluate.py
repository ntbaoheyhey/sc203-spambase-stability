"""Batched evaluator adapter. Use only after the recorded T8 parity gate passes."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import inspect
import json
from pathlib import Path
import time
import numpy as np


class BatchEvaluator:
    def __init__(self,pinned,extra,device='cuda:0',batch_items=4,cpu_workers=2):
        import torch
        self.pinned,self.extra=pinned,extra
        self.device=device;self.batch_items=batch_items;self.cpu_workers=cpu_workers
        torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
        assert not pinned.pq.model.enable_autocast
        pinned.pq.device=torch.device(device);pinned.pq.model.to(device)
        pinned.pq.batch_size=12
        closure=inspect.getclosurevars(pinned.clap).nonlocals
        self.branch=closure['branch'].to(device)
        self.projection=closure['projection'].to(device)
        self.reference_mel={}

    def cheap(self,wave,reference,reference_hash):
        # Pinned float32 mono/logmel and independently normalized SSIM/KL.
        # Callers supply a hash of exact reference bytes plus support length.
        ns=self.pinned.ns
        if reference_hash not in self.reference_mel:
            self.reference_mel[reference_hash]=ns['logmel'](reference)
        a,b=ns['logmel'](wave),self.reference_mel[reference_hash]
        return dict(mel_ssim=float(ns['compute_ssim'](a,b)),
                    kl_x1000=float(ns['compute_kl'](a,b)*1000))

    def clap_batch(self,waves):
        import librosa
        import torch
        import torch.nn.functional as F
        crops=[]
        for wave in waves:
            mono=librosa.resample(wave.astype(np.float32).mean(1),orig_sr=44100,target_sr=48000,res_type='soxr_hq')
            three=np.zeros((3,480000),dtype=np.float32)
            for i in range(3):
                x=mono[i*480000:(i+1)*480000];three[i,:len(x)]=x
            crops.append(((np.clip(three,-1,1)*32767).astype(np.int16)/32767.).astype(np.float32))
        q=torch.from_numpy(np.concatenate(crops)).to(self.device)
        with torch.inference_mode():
            v=F.normalize(self.projection(self.branch({'waveform':q},device=self.device)['embedding']),dim=-1).cpu().numpy().astype(np.float64)
        v=v/np.linalg.norm(v,axis=1,keepdims=True)
        return v.reshape(len(waves),3,-1).mean(axis=1)

    def evaluate(self,rows):
        import soundfile as sf
        out=[];start=time.perf_counter()
        with ThreadPoolExecutor(max_workers=self.cpu_workers) as pool:
            for offset in range(0,len(rows),self.batch_items):
                batch=rows[offset:offset+self.batch_items]
                waves=[sf.read(r['candidate'],always_2d=True,dtype='float64')[0] for r in batch]
                refs=[sf.read(r['reference'],always_2d=True,dtype='float64')[0] for r in batch]
                assert all(w.shape==c.shape==(1320960,2) for w,c in zip(waves,refs))
                cheap=[pool.submit(self.cheap,w,c,r['reference_hash']) for w,c,r in zip(waves,refs,batch)]
                vis=[pool.submit(self.extra.visqol,Path(r['candidate']),Path(r['reference'])) for r in batch]
                pq=self.pinned.pq.forward([dict(path=r['candidate']) for r in batch])
                embeddings=self.clap_batch(waves)
                for r,s,v,p,e in zip(batch,cheap,vis,pq,embeddings):
                    out.append(dict(item_id=r['item_id'],**s.result(),pq=float(p['PQ']),visqol=v.result()['value'],clap=e.tolist()))
        return out,time.perf_counter()-start


def frechet(embeddings,reference):
    """Set-level Gaussian FAD, PSD eigensolver; never a per-item score."""
    a,b=np.asarray(embeddings,dtype=np.float64),np.asarray(reference,dtype=np.float64)
    assert a.ndim==b.ndim==2 and a.shape[1]==b.shape[1] and len(a)>1 and len(b)>1
    ca,cb=np.cov(a,rowvar=False),np.cov(b,rowvar=False)
    ev,q=np.linalg.eigh(ca);root=(q*np.sqrt(np.maximum(ev,0)))@q.T
    inner=root@cb@root;inner=(inner+inner.T)/2
    value=float(np.sum((a.mean(0)-b.mean(0))**2)+np.trace(ca)+np.trace(cb)-2*np.sqrt(np.maximum(np.linalg.eigvalsh(inner),0)).sum())
    return max(0.,value)


def main():
    p=argparse.ArgumentParser();p.add_argument('spec');p.add_argument('--output',required=True)
    p.add_argument('--batch-items',type=int,default=4);p.add_argument('--device',default='cuda:0')
    args=p.parse_args();assert Path('/kaggle/input').exists(),'Kaggle-only evaluator'
    from metric_runtime import Metrics
    from ablation_metrics import Extras
    spec=json.loads(Path(args.spec).read_text());pinned=Metrics(spec)
    evaluator=BatchEvaluator(pinned,Extras(pinned,spec),args.device,args.batch_items)
    rows,wall=evaluator.evaluate(spec['evaluation_rows'])
    Path(args.output).write_text(json.dumps(dict(rows=rows,wall_s=wall,validation='REQUIRES_T8_GATE'),indent=2)+'\n')


if __name__=='__main__':main()
