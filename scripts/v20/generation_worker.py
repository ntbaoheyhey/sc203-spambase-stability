"""Pinned Kaggle T4 V/S generation; never evaluate or read fresh-test targets."""
import collections
import hashlib
import json
import os
from pathlib import Path
import threading
import time
import urllib.request

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''): h.update(b)
    return h.hexdigest()

def write(p,r):
    with Path(p).open('x') as f: json.dump(r,f,indent=2,allow_nan=False)

def assets(spec):
    indexed=collections.defaultdict(list)
    for p in Path('/kaggle/input').rglob('*'):
        if p.is_file(): indexed[p.stat().st_size].append(p)
    root=Path('/kaggle/temp/v20-assets')
    for pin in spec['assets']['files']:
        if pin['path'].endswith(('.md',)): continue
        target=root/pin['role']/pin['path']
        target.parent.mkdir(parents=True,exist_ok=True)
        found=next((p for p in indexed[pin['bytes']] if sha(p)==pin['sha256']),None)
        if found:
            target.symlink_to(found)
        else:
            assert pin['role']!='vae', 'Pinned private VAE input missing'
            model=spec['assets']['models'][pin['role']]
            url='https://huggingface.co/'+model['repo']+'/resolve/'+model['revision']+'/'+pin['path']
            with urllib.request.urlopen(url,timeout=120) as r,target.open('xb') as f:
                while True:
                    block=r.read(8*1024*1024)
                    if not block: break
                    f.write(block)
        assert target.stat().st_size==pin['bytes'] and sha(target)==pin['sha256']
    return root

def main(spec):
    start=time.monotonic()
    out=Path('generated');out.mkdir(exist_ok=False)
    completed=[];times=[];result={}
    def deadline():
        write(out/'hard-timeout.json',dict(completed=len(completed),wall_s=time.monotonic()-start))
        os._exit(124)
    timer=threading.Timer(spec['worker_timeout_s'],deadline);timer.daemon=True;timer.start()
    try:
        import numpy as np
        import torch
        import soundfile as sf
        import yaml
        from safetensors.torch import load_file
        from diffusers import AutoencoderOobleck
        assert torch.cuda.is_available() and 1<=torch.cuda.device_count()<=2
        assert all('T4' in torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count()))
        for path,digest in spec['source_hashes'].items(): assert sha(path)==digest
        source_rows={}
        for p in Path('/kaggle/input').rglob('prepared-audio/result.json'):
            r=json.loads(p.read_text())
            if r['status']=='COMPLETE':
                for row in r['rows']:
                    assert row['id'] not in source_rows
                    source_rows[row['id']]=(p.parent/row['id'],row)
        assert {r['id'] for r in spec['rows']}<=set(source_rows)
        runtime=assets(spec)
        from model import TangoFlux
        model=TangoFlux(yaml.safe_load(Path('configs/tangoflux_config.yaml').read_text())['model'],
            text_encoder_dir=str(runtime/'text'))
        state=load_file(str(runtime/'sonicmaster/model.safetensors'))
        loaded=model.load_state_dict(state,strict=False)
        assert set(loaded.missing_keys)<={'text_encoder.encoder.embed_tokens.weight'} and not loaded.unexpected_keys
        del state
        model=model.to('cuda').eval().requires_grad_(False)
        vae=AutoencoderOobleck.from_pretrained(str(runtime/'vae/vae'),local_files_only=True).to('cuda').eval().requires_grad_(False)
        torch.backends.cuda.matmul.allow_tf32=True
        torch.backends.cudnn.allow_tf32=True
        write(out/'run-lock.json',dict(code_commit=spec['code_commit'],seed=0,steps=10,
            guidance=1,solver='Euler',precision='float32',vae_mode='mode',
            tf32_matmul=True,tf32_cudnn=True,allocated_t4_count=torch.cuda.device_count(),
            runtime=json.loads(Path('runtime-lock.json').read_text()),sources=spec['source_hashes']))
        grouped=collections.defaultdict(list)
        for row in spec['rows']: grouped[row['source_id']].append(row)
        # Complete dev sources first; never begin a fresh source without headroom.
        for source,rows in grouped.items():
            estimate=max(times[-14:])*1.5 if times else 60
            if time.monotonic()-start+7*estimate+60>=spec['worker_timeout_s']:
                result=dict(status='BUDGET_LIMITED_COMPLETE_SOURCES');break
            assert len(rows)==7
            for row in rows:
                tick=time.monotonic();folder=out/row['id'];folder.mkdir()
                parent,rec=source_rows[row['id']]
                assert rec['source_id']==source and rec['role']==row['role']
                assert rec['revision']==spec['dataset_revision']
                for b,pin in rec['hashes'].items():
                    assert b in (['X','C'] if row['role'].startswith('dev-') else ['X'])
                    assert sha(parent/(b+'.wav'))==pin['wav_sha256']
                x,sr=sf.read(parent/'X.wav',always_2d=True)
                assert sr==44100 and x.shape==(1323000,2)
                write(folder/'intent.json',dict(id=row['id'],source_id=source,prompt=row['prompt'],
                    input_sha256=rec['hashes']['X']['wav_sha256'],settings='run-lock.json'))
                with torch.inference_mode():
                    latent=vae.encode(torch.tensor(x.T,dtype=torch.float32,device='cuda').unsqueeze(0)).latent_dist.mode()
                    v=vae.decode(latent).sample.cpu().clamp(-1,1).squeeze(0).numpy().T
                    pred=model.inference_flow(latent.transpose(1,2),row['prompt'],audiocond_latents=None,
                        num_inference_steps=10,timesteps=None,guidance_scale=1.,duration=30,seed=0,
                        disable_progress=True,num_samples_per_prompt=1,callback_on_step_end=None,solver='Euler')
                    s=vae.decode(pred.transpose(2,1)).sample.cpu().clamp(-1,1).squeeze(0).numpy().T
                assert v.shape==s.shape==(1320960,2) and np.isfinite(v).all() and np.isfinite(s).all()
                for b,wave in [('V',v),('S',s)]: sf.write(folder/(b+'.wav'),wave,44100,subtype='PCM_16')
                seconds=time.monotonic()-tick;times.append(seconds)
                r=dict(id=row['id'],source_id=source,role=row['role'],seconds=seconds,
                    hashes={b:sha(folder/(b+'.wav')) for b in ('V','S')},metric_calls=0)
                write(folder/'receipt.json',r);completed.append(r)
                print(json.dumps(dict(completed=len(completed),expected=len(spec['rows']),seconds=seconds)),flush=True)
        else: result=dict(status='COMPLETE')
    except BaseException as e:
        result=dict(status='STOPPED',error_type=type(e).__name__,error=str(e),restart_allowed=False)
        raise
    finally:
        result.update(completed=len(completed),expected=len(spec['rows']),rows=completed,
            wall_s=time.monotonic()-start,seconds_per_clip=times,metric_calls=0,fresh_test_target_accessed=False)
        write(out/'result.json',result);timer.cancel()
