"""DEV_FIT renders using byte-pinned PR5 geometry; scoring remains owned by C3."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import time
import numpy as np
import soundfile as sf
import torch
from .data import AudioManifest, assert_source_disjoint, file_hash
from .model import IADDecoder
from .train import load_vae, VAE_CONFIG_SHA, VAE_WEIGHTS_SHA
from .vendor.fullsong_chunking import make_vae_native_geometry, make_overlapping_chunks, crossfade_and_trim

PR5_HELPER_SHA = '203076095061775920f80de43e3bcc34ef8637f71fb28db54277f00a8de35fcb'


@torch.inference_mode()
def render_waveform(model, clean, degraded, geometry, strengths, latent_chunks=None):
    if model.training or clean.ndim != 2 or clean.shape[0] != 2:
        raise ValueError('Render requires eval mode and native stereo CT waveform')
    if model.no_x and (degraded is not None or strengths != [1.0]):
        raise ValueError('DFT0 must never consume X or use a strength sweep')
    clean_chunks = make_overlapping_chunks(clean, geometry)
    x_chunks = make_overlapping_chunks(degraded, geometry) if degraded is not None else None
    if latent_chunks is None:
        z_chunks = [model.encode_clean(chunk[None]) for chunk in clean_chunks]
    else:
        if len(latent_chunks) != len(clean_chunks):
            raise ValueError('Sonic latent count differs from native chunk geometry')
        z_chunks = [z[None].to(clean.device) for z in latent_chunks]
    outputs = {}
    for strength in strengths:
        waves = []; peaks = []; clipped = []; total = []
        for index,z in enumerate(z_chunks):
            x = x_chunks[index][None] if x_chunks is not None and strength != 0 else None
            raw = model(z,x,w=strength)
            if raw.shape != (1,2,geometry.chunk_size) or not torch.isfinite(raw).all():
                raise ValueError('Decoder produced nonfinite or wrong-length audio')
            peaks.append(float(raw.abs().max()))
            clipped.append(int((raw.abs()>1).sum()));total.append(raw.numel())
            waves.append(raw.cpu().clamp(-1,1))
        wave = crossfade_and_trim(waves,geometry,clean.shape[-1]).squeeze(0).T.contiguous().numpy()
        if wave.shape != (clean.shape[-1],2) or not np.isfinite(wave).all():
            raise ValueError('PR5 output support differs from native input')
        outputs[strength] = (wave,dict(raw_chunk_peak=max(peaks),
             raw_chunk_clipped_fraction=sum(clipped)/sum(total),
             starts=[i*geometry.stride for i in range(len(clean_chunks))],
             valid_samples=[min(geometry.chunk_size,clean.shape[-1]-i*geometry.stride)
                            for i in range(len(clean_chunks))],
             clamp='per decoded chunk before PR5 crossfade',
             fitted_gain=False,fitted_lag=False))
    return outputs


def load_render_checkpoint(path, expected_sha256, vae_directory, device):
    if file_hash(path) != expected_sha256:
        raise ValueError('Checkpoint SHA256 mismatch')
    state = torch.load(path,map_location='cpu',weights_only=False)
    recipe = state['recipe']
    if recipe['vae_config_sha256'] != VAE_CONFIG_SHA or recipe['vae_weights_sha256'] != VAE_WEIGHTS_SHA:
        raise ValueError('Training used a different base VAE')
    model = IADDecoder(load_vae(vae_directory,device),width=recipe['width'],no_x=recipe['no_x']).to(device).eval()
    model.load_learned_state(state['learned'])
    return model,recipe,state['step']


def arguments():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('manifest','manifest-sha256','split-lock-sha256','data-root','training-manifest',
                 'training-manifest-sha256','vae-dir','checkpoint','checkpoint-sha256','output','code-commit'):
        p.add_argument('--'+name,required=True)
    p.add_argument('--strengths',default='0,0.25,0.5,0.75,1')
    p.add_argument('--row-start',type=int,default=0)
    p.add_argument('--row-count',type=int,required=True)
    return p.parse_args()


def render(args):
    if not (Path('/')/'kaggle'/'input').is_dir() or not torch.cuda.is_available():
        raise RuntimeError('Scientific rendering only on Kaggle CUDA')
    helper=Path(__file__).parent/'vendor/fullsong_chunking.py'
    if file_hash(helper)!=PR5_HELPER_SHA:
        raise ValueError('PR5 geometry source changed')
    torch.backends.cuda.matmul.allow_tf32=True
    torch.backends.cudnn.allow_tf32=True
    torch.backends.cudnn.benchmark=False
    torch.set_num_threads(2)
    data=AudioManifest(args.manifest,args.manifest_sha256,'DEV_FIT',args.data_root,
                       split_lock_sha256=args.split_lock_sha256)
    train=AudioManifest(args.training_manifest,args.training_manifest_sha256,'POOL_TRAIN',
                        Path(args.training_manifest).parent,split_lock_sha256=args.split_lock_sha256)
    assert_source_disjoint(train,data)
    strengths=[float(w) for w in args.strengths.split(',')]
    if len(set(strengths))!=len(strengths) or not strengths or any(not 0<=w<=1 for w in strengths):
        raise ValueError('Strengths must be unique and in [0,1]')
    if args.row_start<0 or args.row_count<1 or args.row_start+args.row_count>len(data.rows):
        raise ValueError('Requested shard exceeds pinned DEV_FIT membership')
    model,recipe,step=load_render_checkpoint(args.checkpoint,args.checkpoint_sha256,args.vae_dir,'cuda:0')
    if recipe['manifest_sha256']!=args.training_manifest_sha256:
        raise ValueError('Training membership differs from checkpoint')
    if recipe['latent_source']!='oracle':
        raise ValueError('Sonic NCT release must be bound before practical rendering')
    geometry=make_vae_native_geometry(model.hop,645,44100)
    output=Path(args.output);output.mkdir(parents=True,exist_ok=False)
    rows=[];started=time.monotonic()
    for row in data.rows[args.row_start:args.row_start+args.row_count]:
        clean=data._read(row['clean']).to('cuda:0')
        x=None if model.no_x or strengths==[0.0] else data._read(row['degraded']).to('cuda:0')
        rendered=render_waveform(model,clean,x,geometry,strengths)
        for w,(wave,diagnostic) in rendered.items():
            arm='DFT0_ORACLE' if model.no_x else f'IAD_ORACLE_w{int(round(w*1000)):04d}'
            relative=Path('items')/row['variant_id']/(arm+'.wav')
            target=output/relative;target.parent.mkdir(parents=True,exist_ok=True)
            sf.write(target,wave,44100,subtype='FLOAT')
            rows.append(dict(source_id=row['source_id'],row_id=row['variant_id'],arm=arm,w=w,split='DEV_FIT',
                groups=row.get('groups',[row['group']]),types=row['degradations'],
                path=relative.as_posix(),sha256=file_hash(target),bytes=target.stat().st_size,
                frames=len(wave),sample_rate=44100,channels=2,export='FLOAT',
                score_support=[0,row['support_samples']],checkpoint_sha256=args.checkpoint_sha256,
                input_c=row['clean'],input_x=None if model.no_x else row['degraded'],**diagnostic))
        # Durable per-source progress; waveform artifacts stay private on Kaggle.
        (output/'rows.json').write_text(json.dumps(rows,indent=2)+'\n')
    manifest=dict(status='COMPLETE',owner='C2',campaign='v33',split='DEV_FIT',rows=rows,
        n_sources=len({r['source_id'] for r in rows}),n_requested_rows=args.row_count,
        dev_manifest_sha256=args.manifest_sha256,training_manifest_sha256=args.training_manifest_sha256,
        split_lock_sha256=args.split_lock_sha256,checkpoint_sha256=args.checkpoint_sha256,
        checkpoint_step=step,training_code_commit=recipe['code_commit'],render_code_commit=args.code_commit,
        latent_source='oracle',pr5_helper_sha256=PR5_HELPER_SHA,scoring='C3 pinned harness, not executed here',
        runtime=dict(torch=torch.__version__,cuda=torch.version.cuda,cudnn=torch.backends.cudnn.version(),
                     gpu=torch.cuda.get_device_name(0),tf32_matmul=True,tf32_cudnn=True),
        wall_s=time.monotonic()-started)
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return manifest


if __name__=='__main__':
    render(arguments())
