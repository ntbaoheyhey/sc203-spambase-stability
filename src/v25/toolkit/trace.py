"""Read-only tensor/method tracing for SonicMaster, with a JSON diff CLI."""
import argparse
from contextlib import contextmanager
import json
from pathlib import Path


def stats(tensor, unit='tensor'):
    import torch
    value=tensor.detach();finite=torch.isfinite(value);v=value[finite].float()
    return dict(shape=list(value.shape),dtype=str(value.dtype),unit=unit,
        frames=int(value.shape[-1]) if unit=='waveform' else None,
        rms=float(v.square().mean().sqrt()) if v.numel() else None,
        peak=float(v.abs().max()) if v.numel() else None,
        clamp_hits=int((value.abs()>=1).sum()),over_range=int((value.abs()>1).sum()),
        nan_count=int(torch.isnan(value).sum()),nonfinite=int((~finite).sum()))


@contextmanager
def method_hooks(engine):
    """Direct encode/decode calls need method hooks; never alter their outputs."""
    import torch
    rows=[];originals=[]
    def install(obj,name,label,unit):
        original=getattr(obj,name);originals.append((obj,name,original))
        def wrapped(*args,**kwargs):
            for i,arg in enumerate(args):
                if torch.is_tensor(arg):
                    rows.append(dict(stage=label+'.input',argument=i,**stats(arg,unit)))
            output=original(*args,**kwargs)
            value=output
            if hasattr(output,'sample') and torch.is_tensor(output.sample):value=output.sample
            if hasattr(output,'latent_dist'):value=output.latent_dist.mean
            if torch.is_tensor(value):
                rows.append(dict(stage=label+'.output',**stats(value,'waveform' if name=='decode' else 'latent')))
            return output
        setattr(obj,name,wrapped)
    try:
        for label,vae in [('vae32',engine.vae32),('vae16',engine.vae16)]:
            if vae is not None:
                install(vae,'encode',label+'.encode','waveform');install(vae,'decode',label+'.decode','latent')
        install(engine.model,'inference_flow','flow','latent')
        yield rows
    finally:
        for obj,name,original in originals:setattr(obj,name,original)


def structure(frames,skip_redundant=False,decoded_frames=1320960):
    from core import chunk_starts,CHUNK,OVERLAP
    starts=chunk_starts(frames,skip_redundant)
    return dict(input_frames=frames,starts=starts,n_chunks=len(starts),
        decoded_frames=[decoded_frames]*len(starts),shortfall_per_chunk=CHUNK-decoded_frames,
        official_stitched_frames=decoded_frames+(len(starts)-1)*(decoded_frames-OVERLAP),
        synthetic_model=True)


def diff(left,right):
    a=left.get('method_trace',left.get('trace',[]));b=right.get('method_trace',right.get('trace',[]))
    result=[]
    for i in range(max(len(a),len(b))):
        x=a[i] if i<len(a) else {};y=b[i] if i<len(b) else {}
        changes={k:dict(left=x.get(k),right=y.get(k)) for k in set(x)|set(y) if x.get(k)!=y.get(k)}
        if changes:result.append(dict(index=i,stage=x.get('stage',y.get('stage')),changes=changes))
    return result


def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='action',required=True)
    d=sub.add_parser('diff');d.add_argument('left');d.add_argument('right');d.add_argument('--output',required=True)
    s=sub.add_parser('structure');s.add_argument('--seconds',type=int,required=True);s.add_argument('--output',required=True)
    r=sub.add_parser('run');r.add_argument('audio');r.add_argument('--runtime',required=True)
    r.add_argument('--model-config',required=True);r.add_argument('--item',required=True)
    r.add_argument('--config',required=True);r.add_argument('--context',required=True);r.add_argument('--output',required=True)
    args=p.parse_args();assert Path('/kaggle/input').exists(),'Kaggle-only analysis'
    if args.action=='diff':
        value=diff(json.loads(Path(args.left).read_text()),json.loads(Path(args.right).read_text()))
    elif args.action=='structure':value=structure(args.seconds*44100)
    else:
        import copy
        import soundfile as sf
        import torch
        from core import Engine,Config
        cfg=Config(**json.loads(Path(args.config).read_text()));cfg.validate()
        engine=Engine(args.runtime,args.model_config,context=json.loads(Path(args.context).read_text()));engine.load()
        if cfg.vae_fp16:engine.vae16=copy.deepcopy(engine.vae32).half()
        audio,sr=sf.read(args.audio,dtype='float32',always_2d=True);assert sr==44100
        with method_hooks(engine) as rows:
            wave,value=engine.infer(torch.from_numpy(audio.T.copy()),json.loads(Path(args.item).read_text()),cfg,
                Path(args.output).with_suffix('')/'chunks')
        value['method_trace']=rows;value['output_stats']=stats(wave,'waveform')
    Path(args.output).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':main()
