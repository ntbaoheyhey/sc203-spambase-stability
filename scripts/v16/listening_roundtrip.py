"""Prepare missing CPU VAE references for the existing26-item listening kit.

No B1 rendering, metric, alignment, parameter selection or listener contact.
"""
from common import *
import resource
import importlib.metadata
import numpy as np
import soundfile as sf
import torch
from threadpoolctl import threadpool_limits


def main():
    ctx=launch('listening-vae-roundtrip',__file__,device='cpu',parameters=dict(
        sources=26,seed=0,vae_path='posterior mode',dtype='float32',threads=2,
        purpose='Missing V reference for v15 listening items; no B1 yet',
        new_methods_scored=False,B1_rendered=False,new_gpu_hours=0))
    guard=mutex('sonicmaster-inference');limits=threadpool_limits(limits=1)
    torch.set_num_threads(2);torch.manual_seed(0)
    prior=Path('outputs/v15_20261107T234821Z');old=prior/'listening'
    selection=read(old/'selection.json');rows=selection['rows']
    assert len(rows)==26 and all(r['official_split']=='train' for r in rows)
    assert read(old/'identity/result.json')['status']=='PASS'
    assert read(old/'inference/result.json')['status']=='complete'
    os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_DATASETS_OFFLINE='1')
    from sonic_refine.offline_assets import resolve_offline_assets
    from diffusers import AutoencoderOobleck
    manifest=Path('outputs/v5_panel_20261106T025157Z/accounts/lquangnhtt/sc203-frozen-assets-20261106/payload/SC203_ASSETS.json')
    assert sha(manifest)==read(old/'inference/plan.json')['assets']['sha256']
    assets=resolve_offline_assets(manifest,OUT/'local-only/listening-vae-assets')
    dest=OUT/'listening-vae-roundtrip';dest.mkdir()
    audio=OUT/'local-only/listening-vae-roundtrip';audio.mkdir()
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        selection=artifact(old/'selection.json'),inference=artifact(old/'inference/plan.json'),
        asset_manifest=artifact(manifest),vae_revision=assets['vae_revision'],
        versions={k:importlib.metadata.version(k) for k in ['torch','diffusers','numpy']},
        caveat='CPU VAE matches v15 listening device/dtype. Existing S used CPU float16 transformer autocast; not a T4-float32 reproduction.'))
    vae=AutoencoderOobleck.from_pretrained(assets['vae'],subfolder='vae',local_files_only=True).cpu().eval().requires_grad_(False)
    receipts=[]
    for row in rows:
        stop();start=time.monotonic();sid=row['id']
        oldintent=read(old/'inference'/(sid+'-intent.json'))
        pin=oldintent['input'];path=Path(pin['path'])
        assert sha(path)==pin['sha256'],'H9 input hash mismatch'
        sonic=read(old/'inference'/(sid+'-result.json'))['waveform']
        assert sha(sonic['path'])==sonic['sha256'],'H9 SonicMaster hash mismatch'
        inp,sr=sf.read(path,always_2d=True,dtype='float32')
        assert sr==44100 and inp.shape==(1323000,2)
        put(dest/(sid+'-intent.json'),dict(utc=now(),sample_id=sid,source_id=row['source_id'],
            input=pin,existing_sonicmaster=sonic,parameters=ctx['parameters'],official_split='train',listening_role=row['listening_role']))
        with torch.inference_mode():
            latent=vae.encode(torch.from_numpy(inp.T.copy()).unsqueeze(0)).latent_dist.mode()
            assert tuple(latent.shape)==(1,64,645)
            wave=vae.decode(latent).sample[0].float().cpu().numpy()
        assert wave.shape==(2,1320960) and np.isfinite(wave).all()
        floatpath=audio/(sid+'.npy')
        with floatpath.open('xb') as stream:np.save(stream,wave,allow_pickle=False)
        wavpath=audio/(sid+'_vae.wav');assert not wavpath.exists()
        sf.write(wavpath,np.clip(wave.T,-1,1),44100,subtype='PCM_16')
        info=sf.info(wavpath);assert info.frames==1320960 and info.channels==2 and info.subtype=='PCM_16'
        result=dict(utc=now(),sample_id=sid,source_id=row['source_id'],official_split='train',
            listening_role=row['listening_role'],waveform=artifact(floatpath),pcm16=artifact(wavpath),
            frames=info.frames,sample_rate=info.samplerate,channels=info.channels,
            latent_sha256=hashlib.sha256(latent.numpy().tobytes()).hexdigest(),
            out_of_range_fraction=float(np.mean(abs(wave)>1)),wall_s=time.monotonic()-start,
            device='cpu',new_methods_scored=False,B1_rendered=False)
        rec=dest/(sid+'-result.json');put(rec,result);receipts.append(artifact(rec))
        print(json.dumps(dict(completed=len(receipts),expected=26,sample_id=sid,wall_s=result['wall_s'])),flush=True)
    result=dict(utc=now(),status='COMPLETE',sources=26,receipts=receipts,
        main=sum(r['listening_role']=='main' for r in rows),training=sum(r['listening_role']!='main' for r in rows),
        wall_s=time.monotonic()-ctx['start'],peak_ram_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        device='cpu',new_gpu_hours=0,new_methods_scored=False,B1_rendered=False,
        delivery_status='V references prepared; B1 audio and final listening QA still blocked by original gates.')
    put(dest/'result.json',result)
    record(ctx,'v16_listening_vae_roundtrip',[dest/'intent.json',dest/'result.json',*[r['path'] for r in receipts]],
        status=result['status'],split='official_train_listening_only',seed=0)
    print(json.dumps({k:v for k,v in result.items() if k!='receipts'}),flush=True)


if __name__=='__main__':main()
