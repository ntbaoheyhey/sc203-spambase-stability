"""DEV_FIT renders using byte-pinned PR5 geometry; scoring remains owned by C3."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import time
import numpy as np
import soundfile as sf
import torch
from .data import AudioManifest, assert_source_disjoint, file_hash, load_manifest
from .model import IADDecoder
from .round2 import Round2Inputs
from .conditioning import SOURCES, SHUFFLE_SEED, shuffled_donors, validate_condition
from .train import load_vae, VAE_CONFIG_SHA, VAE_WEIGHTS_SHA
from .c3_request import C3_SCORER_PIN, load_membership, reference_item, scoring_request
from .vendor.fullsong_chunking import make_vae_native_geometry, make_overlapping_chunks, crossfade_and_trim

PR5_HELPER_SHA = '203076095061775920f80de43e3bcc34ef8637f71fb28db54277f00a8de35fcb'


@torch.inference_mode()
def render_waveform(model, clean, degraded, geometry, strengths, latent_chunks=None, conditioning=None):
    if model.training or clean.ndim != 2 or clean.shape[0] != 2:
        raise ValueError('Render requires eval mode and native stereo CT waveform')
    if model.no_x and (degraded is not None or strengths != [1.0]):
        raise ValueError('DFT0 must never consume X or use a strength sweep')
    clean_chunks = make_overlapping_chunks(clean, geometry)
    x_chunks = make_overlapping_chunks(degraded, geometry) if degraded is not None else None
    extras = dict(conditioning or {})
    vocal = extras.pop('vocal', None)
    vocal_chunks = make_overlapping_chunks(vocal[0], geometry) if vocal is not None else None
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
            inputs = extras.copy() if strength else {}
            if vocal_chunks is not None and strength:
                inputs['vocal'] = vocal_chunks[index][None]
            raw = model(z,x,w=strength,**inputs)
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
    model = IADDecoder(load_vae(vae_directory,device),width=recipe['width'],no_x=recipe['no_x'],
                       prompt_mode=recipe.get('prompt_mode','off'),vocal_mode=recipe.get('vocal_mode','off')).to(device).eval()
    model.load_learned_state(state['learned'])
    return model,recipe,state['step']


def arm_name(no_x, latent_source, strength, x_source='x', prompt_mode='off', vocal_mode='off'):
    if latent_source not in ('oracle', 'sonic'):
        raise ValueError('Unknown decoder latent source')
    if no_x:
        return 'DFT0_'+latent_source.upper()
    if latent_source == 'oracle' and strength == 0:
        return 'C_ORACLE_ROUNDTRIP'
    prefix = {'x': 'IAD', 's_reencode': 'IAD_S', 'shuffled': 'IAD_SHUFFLE'}[x_source]
    if prompt_mode != 'off' or vocal_mode != 'off':
        prefix += f'_P{prompt_mode.upper()}_V{vocal_mode.upper()}'
    return f'{prefix}_{latent_source.upper()}_w{int(round(strength*1000)):04d}'


def arguments():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('manifest','manifest-sha256','split-lock-sha256','data-root','training-manifest',
                 'training-manifest-sha256','vae-dir','checkpoint','checkpoint-sha256','output','code-commit',
                 'membership','membership-sha256','waveform-kernel-ref','render-kernel-ref'):
        p.add_argument('--'+name,required=True)
    p.add_argument('--profile',choices=['fast','full'],default='fast')
    p.add_argument('--strengths',default='0,0.25,0.5,0.75,1')
    p.add_argument('--row-start',type=int,default=0)
    p.add_argument('--row-count',type=int,required=True)
    p.add_argument('--x-source', choices=SOURCES, default='x')
    p.add_argument('--no-prompt', action='store_true')
    p.add_argument('--no-vocal', action='store_true')
    p.add_argument('--shuffle-seed', type=int, default=SHUFFLE_SEED)
    p.add_argument('--training-data-root')
    for name in ('latent-manifest', 'latent-manifest-sha256', 'latent-data-root',
                 'latent-contract-sha256', 'latent-kernel-ref'):
        p.add_argument('--'+name)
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
    membership=load_membership(args.membership,args.membership_sha256)
    strengths=[float(w) for w in args.strengths.split(',')]
    if len(set(strengths))!=len(strengths) or not strengths or any(not 0<=w<=1 for w in strengths):
        raise ValueError('Strengths must be unique and in [0,1]')
    if args.row_start<0 or args.row_count<1 or args.row_start+args.row_count>len(data.rows):
        raise ValueError('Requested shard exceeds pinned DEV_FIT membership')
    model,recipe,step=load_render_checkpoint(args.checkpoint,args.checkpoint_sha256,args.vae_dir,'cuda:0')
    if recipe['manifest_sha256']!=args.training_manifest_sha256:
        raise ValueError('Training membership differs from checkpoint')
    latent_source=recipe['latent_source']
    x_source = getattr(args, 'x_source', 'x')
    validate_condition(x_source, latent_source, model.no_x, checkpoint_source=recipe.get('x_source', 'x'))
    for flag, key in [('no_prompt','prompt_mode'), ('no_vocal','vocal_mode')]:
        if getattr(args, flag, False):
            if getattr(model, key) == 'off':
                raise ValueError('Requested ablation has no trained branch: ' + key)
            setattr(model, key, 'null')
    conditioner = Round2Inputs(model, data, 'cuda:0') if model.extended else None
    donors = {}
    seed = getattr(args, 'shuffle_seed', SHUFFLE_SEED)
    if x_source == 'shuffled':
        cohort_ids = list(membership)[:224]
        by_id = {row['row_id']: row for row in data.rows}
        cohort = [by_id[row_id] for row_id in cohort_ids]
        if len(cohort) != 224 or len({r['source_id'] for r in cohort}) != 32:
            raise ValueError('Shuffling requires the complete DEV_FIT32 donor pool')
        donors = shuffled_donors(cohort, seed)
    train=load_manifest(args.training_manifest,args.training_manifest_sha256,'POOL_TRAIN',
        args.training_data_root or Path(args.training_manifest).parent,
        latent_source=latent_source,split_lock_sha256=args.split_lock_sha256,
        contract_sha256=recipe.get('latent_contract_sha256'))
    assert_source_disjoint(train,data)
    latent_args=[args.latent_manifest,args.latent_manifest_sha256,args.latent_data_root,
                 args.latent_contract_sha256,args.latent_kernel_ref]
    latents=None
    if latent_source=='sonic':
        if not all(latent_args) or args.latent_contract_sha256!=recipe['latent_contract_sha256']:
            raise ValueError('Sonic rendering requires the same pinned NCT contract and a DEV_FIT release')
        latents=load_manifest(args.latent_manifest,args.latent_manifest_sha256,'DEV_FIT',
            args.latent_data_root,latent_source='sonic',split_lock_sha256=args.split_lock_sha256,
            contract_sha256=args.latent_contract_sha256)
        assert_source_disjoint(train,latents)
    elif any(latent_args):
        raise ValueError('Oracle rendering cannot silently ignore supplied Sonic latents')
    if model.no_x and strengths != [1.0]:
        raise ValueError('Full-decoder DFT0 must render only w=1 without X')
    geometry=make_vae_native_geometry(model.hop,645,44100)
    output=Path(args.output);output.mkdir(parents=True,exist_ok=False)
    rows=[];items=[];started=time.monotonic()
    candidate_arms=[arm_name(model.no_x,latent_source,w,x_source,model.prompt_mode,model.vocal_mode) for w in strengths]
    if len(set(candidate_arms))!=len(candidate_arms):
        raise ValueError('Requested strengths collide at arm-name precision')
    for row in data.rows[args.row_start:args.row_start+args.row_count]:
        item=reference_item(data.root,row['c3_record'],membership[row['row_id']],
                            args.split_lock_sha256)
        clean=data._read(row['clean']).to('cuda:0')
        latent_row=latents.bind_waveform_row(row) if latents is not None else None
        condition_row = donors[row['row_id']] if x_source == 'shuffled' else row
        if x_source == 's_reencode':
            condition_data, condition_pin = latents, latent_row['s_float']
        else:
            condition_data, condition_pin = data, condition_row['degraded']
        x = None if model.no_x or strengths == [0.0] else condition_data._read(condition_pin).to('cuda:0')
        condition = dict(x_source=x_source, source_id=condition_row['source_id'],
                         row_id=condition_row['row_id'], sha256=condition_pin['sha256'])
        if x_source != 'x':
            item['conditioning'] = condition
        z=latents.latent_chunks(latent_row) if latent_row is not None else None
        extras = {}
        if conditioner and strengths != [0.0]:
            # Keep the target prompt fixed. Both waveform branches must see the supplied X.
            extras = conditioner.for_row(row, 0, clean.shape[-1], waveform_row=condition_row)
        rendered=render_waveform(model,clean,x,geometry,strengths,latent_chunks=z,conditioning=extras)
        for w,(wave,diagnostic) in rendered.items():
            arm=arm_name(model.no_x,latent_source,w,x_source,model.prompt_mode,model.vocal_mode)
            relative=Path('items')/row['variant_id']/(arm+'.wav')
            target=output/relative;target.parent.mkdir(parents=True,exist_ok=True)
            sf.write(target,wave,44100,subtype='FLOAT')
            reloaded,rate=sf.read(target,dtype='float32',always_2d=True)
            if rate!=44100 or not np.array_equal(reloaded,wave) or sf.info(target).subtype!='FLOAT':
                raise ValueError('FLOAT export changed the rendered native waveform')
            pcm_sha256=hashlib.sha256(reloaded.astype('<f4').tobytes()).hexdigest()
            item['arms'][arm]=dict(path=(Path(output.name)/relative).as_posix(),
                                    sha256=file_hash(target),pcm_float32_sha256=pcm_sha256)
            rows.append(dict(source_id=row['source_id'],row_id=row['variant_id'],arm=arm,w=w,split='DEV_FIT',
                groups=row.get('groups',[row['group']]),types=row['degradations'],
                path=relative.as_posix(),sha256=file_hash(target),pcm_float32_sha256=pcm_sha256,
                bytes=target.stat().st_size,
                frames=len(wave),sample_rate=44100,channels=2,export='FLOAT',
                score_support=[0,row['support_samples']],checkpoint_sha256=args.checkpoint_sha256,
                input_c=row['clean'],input_x=None if model.no_x or x_source=='s_reencode' else condition_pin,
                conditioning=None if model.no_x else condition,
                latent=None if latent_row is None else latent_row['latent'],**diagnostic))
        # Durable per-source progress; waveform artifacts stay private on Kaggle.
        (output/'rows.json').write_text(json.dumps(rows,indent=2)+'\n')
        items.append(item)
    manifest=dict(status='COMPLETE',owner='C2',campaign='v33',split='DEV_FIT',rows=rows,
        n_sources=len({r['source_id'] for r in rows}),n_requested_rows=args.row_count,
        dev_manifest_sha256=args.manifest_sha256,training_manifest_sha256=args.training_manifest_sha256,
        split_lock_sha256=args.split_lock_sha256,checkpoint_sha256=args.checkpoint_sha256,
        checkpoint_step=step,training_code_commit=recipe['code_commit'],render_code_commit=args.code_commit,
        prompt_mode=model.prompt_mode,vocal_mode=model.vocal_mode,
        x_source=x_source,shuffle_seed=seed if x_source=='shuffled' else None,
        latent_source=latent_source,latent_manifest_sha256=args.latent_manifest_sha256,
        latent_contract_sha256=args.latent_contract_sha256,
        pr5_helper_sha256=PR5_HELPER_SHA,scorer_commit=C3_SCORER_PIN,
        membership_sha256=args.membership_sha256,scoring='C3 pinned harness, not executed here',
        runtime=dict(torch=torch.__version__,cuda=torch.version.cuda,cudnn=torch.backends.cudnn.version(),
                     gpu=torch.cuda.get_device_name(0),tf32_matmul=True,tf32_cudnn=True),
        wall_s=time.monotonic()-started)
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    request=scoring_request(items,candidate_arms,split_lock_sha256=args.split_lock_sha256,
        kernel_sources=[ref for ref in [args.waveform_kernel_ref,args.render_kernel_ref,
                                        args.latent_kernel_ref] if ref],profile=args.profile,
        provenance=dict(manifest_path=f'{output.name}/manifest.json',
            manifest_sha256=file_hash(output/'manifest.json'),render_code_commit=args.code_commit,
            checkpoint_sha256=args.checkpoint_sha256,training_code_commit=recipe['code_commit'],
            training_manifest_sha256=args.training_manifest_sha256,membership_sha256=args.membership_sha256,
            pr5_helper_sha256=PR5_HELPER_SHA))
    (output/'scoring_request.json').write_text(json.dumps(request,indent=2)+'\n')
    return manifest


if __name__=='__main__':
    render(arguments())
