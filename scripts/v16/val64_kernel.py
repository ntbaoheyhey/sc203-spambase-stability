"""Official-val X/V/S/C generation only, float32, bounded within approved WS4."""
import base64
import hashlib
import importlib.metadata
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import zipfile
import zlib

PAYLOAD="__VAL_PAYLOAD__"
START=time.monotonic()
OUT=Path("val64");OUT.mkdir(exist_ok=False)
SPEC=json.loads(zlib.decompress(base64.b64decode(PAYLOAD)))
COMPLETED=[]


def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()


def save(name,value):
    p=OUT/name;part=p.with_suffix(p.suffix+'.part')
    part.write_text(json.dumps(value,indent=2));part.replace(p)


def timeout():
    save('timeout.json',{'status':'hard_worker_deadline','wall_s':time.monotonic()-START,
        'completed':len(COMPLETED),'new_metrics_computed':False})
    os._exit(124)


def main():
    timer=threading.Timer(900,timeout);timer.daemon=True;timer.start()
    inputs=Path.cwd().parent/'input'
    manifests=list(inputs.rglob('SC203_ASSETS.json'))
    archives=list(inputs.rglob('SC203_development.bin'))
    assert len(manifests)==len(archives)==1
    manifest,archive=manifests[0],archives[0]
    assert sha(manifest)==SPEC['assets_manifest_sha256']
    assert sha(archive)==SPEC['archive_sha256'],'H9 development archive hash mismatch'
    work=Path(tempfile.mkdtemp(prefix='sc203-v16-'))
    assets=json.loads(manifest.read_text());runtime=work/'runtime'
    for pin in assets['files']:
        source=manifest.parent/pin['file'];rel=Path(pin['path'])
        assert not rel.is_absolute() and '..' not in rel.parts
        assert source.stat().st_size==pin['bytes'] and sha(source)==pin['sha256'],'H9 model asset hash mismatch'
        dst=runtime/pin['role']/rel;dst.parent.mkdir(parents=True,exist_ok=True)
        dst.symlink_to(source)
    audio=OUT/'audio';audio.mkdir()
    with zipfile.ZipFile(archive) as z:
        for r in SPEC['rows']:
            assert r['official_split']=='val'
            for role in ['input','target']:
                raw=z.read('sc203_run/audio/'+r['id']+'/'+role+'.flac')
                assert hashlib.sha256(raw).hexdigest()==r['hashes'][role],'H9 validation input hash mismatch'
    save('preflight.json',{'status':'PASS','sources':64,'official_split':'val',
        'input_hashes_verified':128,'asset_hashes_verified':len(assets['files']),
        'new_metrics_computed':False})
    subprocess.run([sys.executable,'-m','pip','install','-q','diffusers==0.35.1',
        'transformers==4.57.1','accelerate==1.11.0','torchlibrosa==0.1.0',
        'sentencepiece','datasets','safetensors','librosa==0.11.0','soundfile==0.14.0'],check=True)
    import torch
    import numpy as np
    import soundfile as sf
    import yaml
    from safetensors.torch import load_file
    from diffusers import AutoencoderOobleck
    assert torch.cuda.is_available() and torch.cuda.device_count()<=2
    assert all('T4' in torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count()))
    repo=work/'SonicMaster'
    subprocess.run(['git','clone','--quiet','https://github.com/AMAAI-Lab/SonicMaster.git',str(repo)],check=True)
    subprocess.run(['git','-C',str(repo),'checkout','--quiet',SPEC['code_commit']],check=True)
    assert subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()==SPEC['code_commit']
    sys.path.insert(0,str(repo.resolve()))
    from model import TangoFlux
    model=TangoFlux(yaml.safe_load((repo/'configs/tangoflux_config.yaml').read_text())['model'],
        text_encoder_dir=str(runtime/'text'))
    state=load_file(str(runtime/'sonicmaster/model.safetensors'))
    loaded=model.load_state_dict(state,strict=False)
    assert set(loaded.missing_keys)<={'text_encoder.encoder.embed_tokens.weight'} and not loaded.unexpected_keys
    del state
    model=model.to('cuda').eval().requires_grad_(False)
    vae=AutoencoderOobleck.from_pretrained(str(runtime/'vae/vae'),local_files_only=True).to('cuda').eval().requires_grad_(False)
    torch.backends.cuda.matmul.allow_tf32=True;torch.backends.cudnn.allow_tf32=True
    lock={'code_commit':SPEC['code_commit'],'weights_sha256':SPEC['weights_sha256'],
        'vae_revision':assets['models']['vae']['revision'],'text_revision':assets['models']['text']['revision'],
        'model_revision':assets['models']['sonicmaster']['revision'],
        'seed':0,'steps':10,'guidance':1,'solver':'Euler','precision':'float32','vae_mode':'mode',
        'torch':torch.__version__,'device':'Kaggle T4','tf32_matmul':True,'tf32_cudnn':True,
        'allocated_t4_count':torch.cuda.device_count(),'official_split':'val','target_used_for_selection':False,
        'packages':{n:importlib.metadata.version(n) for n in ['diffusers','transformers','numpy','librosa','soundfile']},
        'selection_order':SPEC['selection_order'],'worker_deadline_seconds':900,'session_timeout_seconds':1200}
    save('run_lock.json',lock)
    times=[]
    with zipfile.ZipFile(archive) as z:
        for r in SPEC['rows']:
            elapsed=time.monotonic()-START
            estimate=max(times[-3:])*1.25 if len(times)>=3 else 45
            if elapsed+estimate+30>=880:
                save('budget_stop.json',{'elapsed_s':elapsed,'next_clip_bound_s':estimate,'completed':len(COMPLETED)})
                break
            tick=time.monotonic();sid=r['id']
            for role,branch in [('input','input'),('target','clean')]:
                wave,sr=sf.read(io.BytesIO(z.read('sc203_run/audio/'+sid+'/'+role+'.flac')),always_2d=True)
                assert sr==44100 and wave.shape==(1323000,2)
                sf.write(audio/(sid+'_'+branch+'.wav'),wave,44100,subtype='PCM_16')
            x,sr=sf.read(audio/(sid+'_input.wav'))
            with torch.inference_mode():
                latent=vae.encode(torch.tensor(x.T,dtype=torch.float32,device='cuda').unsqueeze(0)).latent_dist.mode()
                v=vae.decode(latent).sample.cpu().clamp(-1,1).squeeze(0).numpy().T
                pred=model.inference_flow(latent.transpose(1,2),r['prompt'],audiocond_latents=None,
                    num_inference_steps=10,timesteps=None,guidance_scale=1.,duration=30,seed=0,
                    disable_progress=True,num_samples_per_prompt=1,callback_on_step_end=None,solver='Euler')
                s=vae.decode(pred.transpose(2,1)).sample.cpu().clamp(-1,1).squeeze(0).numpy().T
            assert v.shape==s.shape==(1320960,2) and np.isfinite(v).all() and np.isfinite(s).all()
            for branch,wave in [('vae',v),('sonicmaster',s)]:sf.write(audio/(sid+'_'+branch+'.wav'),wave,44100,subtype='PCM_16')
            seconds=time.monotonic()-tick;times.append(seconds)
            rec={'sample_id':sid,'source_id':r['source_id'],'official_split':'val','prompt':r['prompt'],
                'specifics':r['specifics'],'seconds':seconds,
                'hashes':{b:sha(audio/(sid+'_'+b+'.wav')) for b in ['input','clean','vae','sonicmaster']}}
            COMPLETED.append(rec);save(sid+'-receipt.json',rec);save('progress.json',{'completed':len(COMPLETED),'rows':COMPLETED})
            print(json.dumps({'done':len(COMPLETED),'target':64,'seconds':seconds}),flush=True)
    save('result.json',{'status':'COMPLETE' if len(COMPLETED)==64 else 'BUDGET_LIMITED_SUBSET',
        'completed':len(COMPLETED),'expected':64,'rows':COMPLETED,'wall_s':time.monotonic()-START,
        'new_metrics_computed':False,'official_split':'val'})
    timer.cancel()


if __name__=='__main__':
    try:main()
    except BaseException as e:
        save('error.json',{'error_type':type(e).__name__,'message':str(e),'completed':len(COMPLETED),
            'wall_s':time.monotonic()-START,'retry_allowed':False})
        raise
