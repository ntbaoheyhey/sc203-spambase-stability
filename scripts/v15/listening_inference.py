"""Locked SonicMaster CPU listening inference, separate from the R2 cohort."""
from common import *
import sys
import resource
import numpy as np
import soundfile as sf
import torch
import yaml
from threadpoolctl import threadpool_limits


def main():
    ctx = launch('listening-inference', 'scripts/v15/listening_inference.py', parameters={'sources':26,'device':'cpu','steps':10,'solver':'Euler','seed':0,'guidance':1})
    guard = mutex('sonicmaster-inference'); slot = mutex('heavy-cpu-slot-1')
    limits = threadpool_limits(limits=1); torch.set_num_threads(2)
    assert read(OUT/'listening/identity/result.json')['status']=='PASS'
    assert read(OUT/'prereg-commit.json')['file']['sha256']==sha(DOCS/'PREREG_v15.md')
    os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_DATASETS_OFFLINE='1')
    from sonic_refine.offline_assets import resolve_offline_assets
    manifest = Path('outputs/v5_panel_20261106T025157Z/accounts/lquangnhtt/sc203-frozen-assets-20261106/payload/SC203_ASSETS.json')
    assets = resolve_offline_assets(manifest,OUT/'local-only/listening-model-assets')
    sys.path.insert(0,str(Path('vendor/sonicmaster').resolve()))
    from model import TangoFlux
    from safetensors.torch import load_file
    from diffusers import AutoencoderOobleck
    config = yaml.safe_load(Path('vendor/sonicmaster/configs/tangoflux_config.yaml').read_text())['model']
    model = TangoFlux(config=config,text_encoder_dir=assets['text'])
    weights = load_file(assets['checkpoint']); missing,extra = model.load_state_dict(weights,strict=False)
    assert not extra and all(k.startswith('text_encoder.') for k in missing)
    del weights
    model.cpu().eval().requires_grad_(False)
    original = model.encode_text
    def text_fp32(prompts):
        with torch.autocast('cpu',enabled=False):return original(prompts)
    model.encode_text = text_fp32
    vae = AutoencoderOobleck.from_pretrained(assets['vae'],subfolder='vae',local_files_only=True).cpu().eval().requires_grad_(False)
    dest = OUT/'listening/inference'; dest.mkdir()
    put(dest/'plan.json',{'utc':now(),'prereg':artifact(DOCS/'PREREG_v15.md'),'selection':artifact(OUT/'listening/selection.json'),'identity':artifact(OUT/'listening/identity/result.json'),'assets':artifact(manifest),'device':'CPU; listening conditions only, not R2','parameters':ctx['parameters'],'transformer_autocast':'float16','vae_text':'float32'})
    receipts=[]
    for row in read(OUT/'listening/selection.json')['rows']:
        stop(); started = time.monotonic()
        folder = OUT/'local-only/listening-inputs'/row['id']; path = folder/'input.flac'
        receipt_paths=[OUT/'listening/download-parquet-repair1'/(row['id']+'.json'),OUT/'listening/download'/(row['id']+'.json')]
        receipt=next(read(p) for p in receipt_paths if p.exists())
        expected=next(p['sha256'] for p in receipt['files'] if p['path']==str(path)); assert sha(path)==expected
        inp,sr=sf.read(path,dtype='float32',always_2d=True); assert sr==44100 and inp.T.shape==(2,1323000)
        put(dest/(row['id']+'-intent.json'),{'utc':now(),'source_id':row['source_id'],'parameters':ctx['parameters'],'input':artifact(path)})
        with torch.inference_mode():
            latent=vae.encode(torch.from_numpy(inp.T.copy()).unsqueeze(0)).latent_dist.mode().transpose(1,2)
            assert latent.shape==(1,645,64)
            with torch.autocast('cpu',dtype=torch.float16):
                pred=model.inference_flow(latent,row['prompt'],audiocond_latents=None,num_inference_steps=10,guidance_scale=1,duration=30,seed=0,disable_progress=True,solver='Euler')
            wave=vae.decode(pred.float().transpose(1,2)).sample[0].clamp(-1,1).float().cpu().numpy()
        assert wave.shape==(2,1320960) and np.isfinite(wave).all()
        out=OUT/'local-only/listening-sonicmaster'/(row['id']+'.npy');out.parent.mkdir(parents=True,exist_ok=True)
        with out.open('xb') as f:np.save(f,wave,allow_pickle=False)
        rp=dest/(row['id']+'-result.json')
        put(rp,{'utc':now(),'source_id':row['source_id'],'waveform':artifact(out),'wall_s':time.monotonic()-started,'device':'cpu','test_scored':False,'role':row['listening_role']})
        receipts.append(artifact(rp));print('SonicMaster listening',len(receipts),'/26',row['id'],round(time.monotonic()-started,2),flush=True)
    put(dest/'result.json',{'utc':now(),'status':'complete','sources':26,'receipts':receipts,'device':'cpu','wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start'],'peak_ram_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'R2':False,'test_scored':False})
    record(ctx,'v15_listening_inference',[dest/'result.json',dest/'plan.json'])


if __name__=='__main__':main()
