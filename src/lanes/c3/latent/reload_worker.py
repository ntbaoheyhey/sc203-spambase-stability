"""Kaggle consumer validates saved tensors and decodes them without transformer."""
import hashlib
import json
from pathlib import Path
import sys
import time
from .worker import prepare_assets,sha,write_json,BASE


def main(spec):
    assert (Path('/')/'kaggle/input').is_dir()
    started=time.monotonic();prepare_assets(spec)
    import numpy as np
    import soundfile as sf
    import torch
    from diffusers import AutoencoderOobleck
    sys.path.insert(0,str((BASE/'vendor/SM5').resolve()))
    from fullsong_chunking import make_vae_native_geometry,crossfade_and_trim
    torch.backends.cuda.matmul.allow_tf32=True;torch.backends.cudnn.allow_tf32=True
    pins=json.loads((BASE/'sonicmaster_pins.json').read_text())
    vae=AutoencoderOobleck.from_pretrained('stabilityai/stable-audio-open-1.0',subfolder='vae',
        revision=pins['assets']['models']['vae']['revision'],cache_dir=str(Path('c3-v33-hub-cache').resolve()),
        local_files_only=True).to('cuda').eval().requires_grad_(False)
    geometry=make_vae_native_geometry(vae_hop_length=vae.hop_length,model_audio_seq_len=645,vae_sample_rate=vae.sampling_rate)
    out=Path('c3-v33-latent-reload');out.mkdir(exist_ok=True);checks=[]
    for pin in spec['records']:
        hits=[p for p in (Path('/')/'kaggle/input').rglob('items/'+pin['row_id']+'/record.json') if sha(p)==pin['sha256']]
        assert len(hits)==1;folder=hits[0].parent;record=json.loads(hits[0].read_text())
        assert record['split_lock_sha256']==spec['split_lock_sha256'] and record['engine']=='SM5_PR5_FP32'
        assert record['contract_sha256']==spec['contract_sha256']
        for relative in ['vendor/SM5/fullsong_chunking.py','sonicmaster_pins.json']:
            name=str(BASE/relative);assert record['source_hashes'][name]==sha(name)
        for file in record['files']:
            path=folder/file['name'];assert path.stat().st_size==file['bytes'] and sha(path)==file['sha256']
        for role in ['C','X']:
            wave,rate=sf.read(folder/(role+'.flac'),dtype='float32',always_2d=True)
            assert rate==44100 and wave.shape==(1323000,2) and np.isfinite(wave).all()
            assert hashlib.sha256(wave.astype('<f4').tobytes()).hexdigest()==record[role+'_pcm_float32_sha256']
        with np.load(folder/'latents.npz',allow_pickle=False) as arrays:
            assert set(arrays.files)=={'z_hat','z_x'}
            for key in ['z_hat','z_x']:
                a=arrays[key];assert a.shape==(2,64,645) and a.dtype==np.float32 and np.isfinite(a).all()
            deltas={}
            for key,filename in [('z_hat','S_FLOAT.wav'),('z_x','Cv_FLOAT.wav')]:
                with torch.inference_mode():
                    chunks=[vae.decode(torch.from_numpy(z[None]).to('cuda')).sample.cpu().clamp(-1,1) for z in arrays[key]]
                    decoded=crossfade_and_trim(chunks,geometry,1323000).squeeze(0).T.numpy()
                saved,rate=sf.read(folder/filename,dtype='float32',always_2d=True)
                assert rate==44100 and decoded.shape==saved.shape==(1323000,2)
                delta=float(np.max(np.abs(decoded-saved)))
                deltas[filename]=dict(max_abs_delta=delta,exact_float=bool(np.array_equal(decoded,saved)))
                assert delta<=0.0001,'Reload drift requires diagnosis'
                if key=='z_hat':
                    temporary=out/'reload.wav';sf.write(temporary,decoded,44100,subtype='PCM_16')
                    pcm,_=sf.read(temporary,dtype='float32',always_2d=True)
                    reference,_=sf.read(folder/'S.wav',dtype='float32',always_2d=True)
                    delta=float(np.max(np.abs(pcm-reference)))
                    deltas['S.wav']=dict(max_abs_delta=delta,exact_pcm=bool(np.array_equal(pcm,reference)))
                    assert delta<=0.0001
                    temporary.unlink()
        checks.append(dict(row_id=pin['row_id'],record_sha256=pin['sha256'],n_files_verified=len(record['files']),
            latent_shape=[2,64,645],latent_dtype='float32',deltas=deltas,status='PASS'))
    write_json(out/'result.json',dict(status='PASS',checks=checks,n_items=len(checks),
        split_lock_sha256=spec['split_lock_sha256'],contract_sha256=spec['contract_sha256'],
        source_hashes=spec['source_hashes'],wall_s=time.monotonic()-started,metric_calls=0,
        scope='Saved-file integrity and numeric latent reload; no training or scientific scores',
        runtime=dict(torch=torch.__version__,cuda=torch.version.cuda,gpu=torch.cuda.get_device_name(0),tf32_matmul=True,tf32_cudnn=True)))
