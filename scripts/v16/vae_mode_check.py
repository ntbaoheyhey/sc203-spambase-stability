"""Check the pinned VAE mode path with repeated calls and distinct seeds."""
from common import *
import sys
import importlib.metadata
import numpy as np
import soundfile as sf
import torch
from threadpoolctl import threadpool_limits


def main():
    ctx=launch('vae-mode-check','scripts/v16/vae_mode_check.py',device='mps',
        parameters={'seed_sequence':[0,0,1],'path':'encode.latent_dist.mode -> decode','selection':False})
    guard=mutex('sonicmaster-inference');limits=threadpool_limits(limits=1);torch.set_num_threads(2)
    assert torch.backends.mps.is_available()
    dest=OUT/'vae-mode-check';dest.mkdir()
    os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
    from sonic_refine.offline_assets import resolve_offline_assets
    from diffusers import AutoencoderOobleck
    manifest=Path('outputs/v5_panel_20261106T025157Z/accounts/lquangnhtt/sc203-frozen-assets-20261106/payload/SC203_ASSETS.json')
    assets=resolve_offline_assets(manifest,OUT/'local-only/vae-mode-check/assets')
    spec=read('outputs/v7b_20261107T042646Z/blend-a1/spec.json')
    row=sorted(spec['rows'],key=lambda r:hashlib.sha256((str(r['source_id'])+'v16-vae-mode').encode()).hexdigest())[0]
    base=Path('outputs/v5_panel_20261106T025157Z/b1/download/outputs/v5_panel_20261106T025157Z/b1/panel')
    inp=base/'audio'/row['id']/'input.flac'
    audio,sr=sf.read(inp,always_2d=True,dtype='float32');assert sr==44100 and audio.shape==(1323000,2)
    put(dest/'intent.json',{'utc':now(),'input':artifact(inp),'id':row['id'],'source_id':row['source_id'],
        'official_split':'val','asset_manifest':artifact(manifest),'vae_revision':assets['vae_revision'],
        'seed_sequence':[0,0,1],'target_audio_loaded':False,'new_methods_scored':False})
    vae=AutoencoderOobleck.from_pretrained(assets['vae'],subfolder='vae',local_files_only=True).to('mps').eval().requires_grad_(False)
    x=torch.from_numpy(audio.T.copy()).to('mps').unsqueeze(0);results=[];first=None;first_decode=None;sampled=[]
    local=OUT/'local-only/vae-mode-check';local.mkdir(exist_ok=True)
    for i,seed in enumerate([0,0,1]):
        stop();torch.manual_seed(seed);torch.mps.manual_seed(seed)
        with torch.inference_mode():
            dist=vae.encode(x).latent_dist;z=dist.mode();d=vae.decode(z).sample
            latent=z.cpu().numpy();wave=d.cpu().numpy();sample=dist.sample().cpu().numpy()
        torch.mps.synchronize()
        if first is None:first=latent.copy();first_decode=wave.copy()
        result={'index':i,'seed':seed,'latent_shape':list(latent.shape),'decode_shape':list(wave.shape),
            'latent_max_abs_vs_first':float(np.abs(latent-first).max()),
            'decode_max_abs_vs_first':float(np.abs(wave-first_decode).max()),
            'latent_sha256':hashlib.sha256(latent.tobytes()).hexdigest(),
            'decode_sha256':hashlib.sha256(wave.tobytes()).hexdigest(),
            'sample_sha256':hashlib.sha256(sample.tobytes()).hexdigest()}
        results.append(result);sampled.append(sample);print(json.dumps(result),flush=True)
    passed=all(r['latent_max_abs_vs_first']==r['decode_max_abs_vs_first']==0 for r in results)
    result={'utc':now(),'status':'PASS' if passed else 'FAIL','checks':results,
        'sampled_seed0_vs1_max_abs':float(np.abs(sampled[0]-sampled[2]).max()),
        'mode_deterministic_in_checked_file':passed,'gpu_reference_mode':'mode, verified from pinned inference source',
        'versions':{n:importlib.metadata.version(n) for n in ['torch','diffusers','numpy']},
        'vae_config':artifact(Path(assets['vae'])/'vae/config.json'),'new_methods_scored':False,
        'limitation':'One official-val file on MPS; code establishes mode semantics, not all-platform bitwise identity.'}
    put(dest/'result.json',result);record(ctx,'v16_vae_mode_check',[dest/'intent.json',dest/'result.json'],status=result['status'],split='official_val',seed=[0,0,1])


if __name__=='__main__':main()
