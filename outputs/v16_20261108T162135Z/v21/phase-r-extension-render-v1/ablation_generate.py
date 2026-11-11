"""Train-only registered interventions, latents and float outputs; no metrics."""
import collections
import json
from pathlib import Path
import time
import numpy as np
import soundfile as sf
import torch
from generation_worker import assets,sha,write

def jobs(rows):
    assert len(rows)==7 and len({r['source_id'] for r in rows})==1
    return ([dict(key='R3-seed'+str(seed),row='R3',seed=seed,steps=10,prompt='',sample_id=None) for seed in (0,1,2)]
        +[dict(key='R4-'+r['id'],row='R4',seed=0,steps=10,prompt=r['prompt'],sample_id=r['id']) for r in rows]
        +[dict(key='R3-steps25',row='R3-steps25',seed=0,steps=25,prompt='',sample_id=None)]
        +[dict(key='R7-'+r['id'],row='R7',seed=0,steps=10,prompt=r['prompt'],sample_id=r['id']) for r in rows])

def main(spec):
    from diffusers import AutoencoderOobleck
    from safetensors.torch import load_file
    import yaml
    from model import TangoFlux
    start=time.monotonic();out=Path('ablation-generated');out.mkdir(exist_ok=False)
    assert all(r['official_split']=='train' for r in spec['rows'])
    assert torch.cuda.is_available() and all('T4' in torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count()))
    assert {p:sha(p) for p in spec['source_hashes']}==spec['source_hashes']
    originals={};existing={}
    for p in Path('/kaggle/input').rglob('prepared-audio/result.json'):
        result=json.loads(p.read_text());assert result['status']=='COMPLETE'
        for row in result['rows']:
            if row['role'].startswith('dev-'): originals[row['id']]=(p.parent/row['id'],row)
    for p in list(Path('/kaggle/input').rglob('generated/*/receipt.json')) + list(Path('generated').glob('*/receipt.json')):
        row=json.loads(p.read_text())
        if row['role'].startswith('dev-'):existing[row['id']]=(p.parent,row)
    assert {r['id'] for r in spec['rows']}<=set(originals)&set(existing)
    runtime=assets(spec)
    model=TangoFlux(yaml.safe_load(Path('configs/tangoflux_config.yaml').read_text())['model'],text_encoder_dir=str(runtime/'text'))
    state=load_file(str(runtime/'sonicmaster/model.safetensors'))
    missing=model.load_state_dict(state,strict=False)
    assert set(missing.missing_keys)<={'text_encoder.encoder.embed_tokens.weight'} and not missing.unexpected_keys
    del state
    model=model.to('cuda').eval().requires_grad_(False)
    vae=AutoencoderOobleck.from_pretrained(str(runtime/'vae/vae'),local_files_only=True).to('cuda').eval().requires_grad_(False)
    torch.backends.cuda.matmul.allow_tf32=True;torch.backends.cudnn.allow_tf32=True
    write(out/'run-lock.json',dict(code_commit=spec['code_commit'],runtime=json.loads(Path('runtime-lock.json').read_text()),
        source_hashes=spec['source_hashes'],seed=[0,1,2],steps=[10,25],precision='float32',vae_mode='mode',
        solver='Euler',guidance=1,tf32_matmul=True,tf32_cudnn=True,allocated_t4_count=torch.cuda.device_count(),
        metric_calls=0,official_split='train',manifest_sha256=spec['manifest_sha256']))
    grouped=collections.defaultdict(list)
    for r in spec['rows']:grouped[r['source_id']].append(r)
    records=[];sources=[]
    for source,rows in sorted(grouped.items()):
        rows=sorted(rows,key=lambda r:r['id']);folder=out/source;folder.mkdir()
        clean_p,rec=originals[rows[0]['id']]
        clean_path=clean_p/'C.wav';assert sha(clean_path)==rec['hashes']['C']['wav_sha256']
        clean,sr=sf.read(clean_path,dtype='float32',always_2d=True)
        assert sr==44100 and clean.shape==(1323000,2)
        assert all(originals[r['id']][1]['hashes']['C']['wav_sha256']==sha(clean_path) for r in rows)
        write(folder/'intent.json',dict(source=source,clean_sha256=sha(clean_path),jobs=jobs(rows),metric_calls=0))
        with torch.inference_mode():
            ec=vae.encode(torch.from_numpy(clean.T.copy())[None].to('cuda')).latent_dist.mode()
        np.save(folder/'EC.npy',ec.cpu().numpy(),allow_pickle=False)
        for job in jobs(rows):
            tick=time.monotonic();target=folder/job['key'];target.mkdir()
            write(target/'intent.json',job)
            latent=ec
            if job['row']=='R7':
                pp,pr=originals[job['sample_id']];xp=pp/'X.wav'
                assert sha(xp)==pr['hashes']['X']['wav_sha256']
                x,sr=sf.read(xp,dtype='float32',always_2d=True);assert sr==44100 and x.shape==clean.shape
                with torch.inference_mode():latent=vae.encode(torch.from_numpy(x.T.copy())[None].to('cuda')).latent_dist.mode()
                np.save(target/'EX.npy',latent.cpu().numpy(),allow_pickle=False)
            with torch.inference_mode():
                pred=model.inference_flow(latent.transpose(1,2),job['prompt'],audiocond_latents=None,
                    num_inference_steps=job['steps'],timesteps=None,guidance_scale=1.,duration=30,seed=job['seed'],
                    disable_progress=True,num_samples_per_prompt=1,callback_on_step_end=None,solver='Euler')
                decoded=vae.decode(pred.transpose(2,1)).sample[0].T.cpu().numpy()
            assert decoded.shape==(1320960,2) and np.isfinite(decoded).all()
            if job['row'] in ('R3','R7','R3-steps25'):
                np.save(target/'Z.npy',pred.transpose(2,1).cpu().numpy(),allow_pickle=False)
                sf.write(target/'float.wav',decoded,44100,subtype='FLOAT')
            sf.write(target/'pcm16.wav',np.clip(decoded,-1,1),44100,subtype='PCM_16')
            r=dict(source_id=source,**job,seconds=time.monotonic()-tick,
                hashes={p.name:sha(p) for p in target.iterdir() if p.suffix in ('.wav','.npy')},
                out_of_range_fraction=float(np.mean(np.abs(decoded)>1)),metric_calls=0)
            if job['row']=='R7':
                pp,pr=existing[job['sample_id']];assert sha(pp/'S.wav')==pr['hashes']['S']
                r['prior_pcm16_sha256']=pr['hashes']['S'];r['pcm16_bit_identical']=sha(target/'pcm16.wav')==pr['hashes']['S']
                # A mismatch is evidence, never a request to replace or rescore the original S.
            write(target/'receipt.json',r);records.append(r)
            print(json.dumps(dict(completed=len(records),expected=len(grouped)*18,source_id=source,row=job['key'])),flush=True)
        # Separate descriptive M/S representation intervention; no R2 rerender.
        ms=np.stack([(clean[:,0]+clean[:,1])/2,(clean[:,0]-clean[:,1])/2],axis=1)
        with torch.inference_mode():
            zms=vae.encode(torch.from_numpy(ms.T.copy())[None].to('cuda')).latent_dist.mode()
            y=vae.decode(zms).sample[0].T.cpu().numpy()
        lr=np.stack([y[:,0]+y[:,1],y[:,0]-y[:,1]],axis=1)
        sf.write(folder/'Cv-MS.wav',np.clip(lr,-1,1),44100,subtype='PCM_16')
        rr=dict(source_id=source,clean_sha256=sha(clean_path),latent_sha256=sha(folder/'EC.npy'),ms_sha256=sha(folder/'Cv-MS.wav'),interventions=18)
        write(folder/'receipt.json',rr);sources.append(rr)
    write(out/'result.json',dict(status='COMPLETE',sources=sources,rows=records,completed=len(records),
        expected=len(grouped)*18,wall_s=time.monotonic()-start,metric_calls=0,official_split='train'))
