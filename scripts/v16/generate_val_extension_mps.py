"""One bounded MPS generation for eight preselected official-val variants."""
from common import *
import importlib.metadata
import resource
import shutil
import sys
import traceback

PLAN=OUT/'val-coverage-extension-plan-v4/plan.json'
POLICY=Path('docs/v16/WS5_VALIDATION_COVERAGE_EXTENSION.md')
DOWNLOAD=OUT/'val-extension-parquet'
DEST=OUT/'val-extension-mps'
MEDIA=OUT/'local-only/val-extension-mps'
ASSETS=Path('outputs/v5_panel_20261106T025157Z/accounts/lquangnhtt/sc203-frozen-assets-20261106/payload/SC203_ASSETS.json')


def main():
    from b1_official_plan import committed_json
    plan,pp=committed_json(PLAN)
    for p in [POLICY,Path(__file__).resolve().relative_to(Path.cwd()),Path('scripts/v15/mps_positional.py')]:
        assert p.read_bytes()==subprocess.check_output(['git','show','HEAD:'+str(p)]),'Generation policy/source must be committed'
    assert read(DOWNLOAD/'result.json')['status']=='COMPLETE'
    ctx=launch('val-extension-mps',__file__,device='mps',parameters=dict(
        plan=pp,policy=artifact(POLICY),samples=8,source_scope='existing 64 official_val sources',
        steps=10,guidance=1,seed=0,solver='Euler',precision='float32',vae_mode='mode',
        new_gpu_hours=0,metric_calls=0,automatic_retries=0,maximum_wall_seconds=5400))
    guard=mutex('sonicmaster-inference');DEST.mkdir();MEDIA.mkdir()
    done=[]
    try:
        import torch
        import numpy as np
        import soundfile as sf
        import yaml
        from threadpoolctl import threadpool_limits
        from sonic_refine.offline_assets import resolve_offline_assets
        limits=threadpool_limits(limits=1);torch.set_num_threads(2)
        assert torch.backends.mps.is_available()
        assert 'AC Power' in subprocess.check_output(['pmset','-g','batt'],text=True)
        assert shutil.disk_usage('.').free>30*2**30
        eq=read('outputs/v15_20261107T234821Z/mps-equivalence8/result.json')
        assert eq['equivalence_pass'] and len(eq['sources_completed'])==8 and all(r['pass'] for r in eq['sources_completed'])
        assert artifact('scripts/v15/mps_positional.py')==eq['positional_patch']['script']
        # Assert the vendored checkpoint path's existing source identity.
        code=read('outputs/v5_panel_20261106T025157Z/code_identity.json')['files']
        vendor_pins=[]
        for p,h in code.items():
            if p.startswith('vendor/sonicmaster/'):
                assert sha(p)==h,'Vendored source changed';vendor_pins.append(artifact(p))
        os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_DATASETS_OFFLINE='1')
        os.environ.pop('PYTORCH_ENABLE_MPS_FALLBACK',None)
        assets=resolve_offline_assets(ASSETS,MEDIA/'assets')
        sys.path.insert(0,str(Path('vendor/sonicmaster').resolve()))
        sys.path.insert(0,str(Path('scripts/v15').resolve()))
        from model import TangoFlux
        from mps_positional import install
        from safetensors.torch import load_file
        from diffusers import AutoencoderOobleck
        _,patch=install()
        assert patch=={k:v for k,v in eq['positional_patch'].items() if k!='script'}
        model=TangoFlux(yaml.safe_load(Path('vendor/sonicmaster/configs/tangoflux_config.yaml').read_text())['model'],text_encoder_dir=assets['text'])
        weights=load_file(assets['checkpoint']);missing,unexpected=model.load_state_dict(weights,strict=False)
        assert not unexpected and all(k.startswith('text_encoder.') for k in missing)
        del weights
        model=model.to('mps').eval().requires_grad_(False)
        vae=AutoencoderOobleck.from_pretrained(assets['vae'],subfolder='vae',local_files_only=True).to('mps').eval().requires_grad_(False)
        lock=dict(utc=now(),parameters=ctx['parameters'],asset_manifest=artifact(ASSETS),
            checkpoint_sha256=sha(assets['checkpoint']),model_revision=assets['model_revision'],
            vae_revision=assets['vae_revision'],text_revision=assets['text_revision'],
            vendor_sources=vendor_pins,positional_patch=patch,equivalence=artifact('outputs/v15_20261107T234821Z/mps-equivalence8/result.json'),
            packages={n:importlib.metadata.version(n) for n in ['torch','diffusers','transformers','numpy','soundfile']},
            device='MPS',device_equivalence_claim=False,tf32=False)
        put(DEST/'run_lock.json',lock)
        for row in plan['added']:
            stop();assert time.monotonic()-ctx['start']<5400
            sid=row['id'];source=DOWNLOAD/(sid+'-receipt.json');download=read(source)
            assert download['official_split']=='val' and download['source_id']==row['source_id']
            for d in download['files'].values():assert sha(d['path'])==d['sha256']
            put(DEST/(sid+'-intent.json'),dict(utc=now(),input=artifact(source),run_lock=artifact(DEST/'run_lock.json'),
                parameters=ctx['parameters'],sample_id=sid,source_id=row['source_id']))
            wave,sr=sf.read(download['files']['input']['path'],dtype='float32',always_2d=True)
            assert sr==44100 and wave.shape==(1323000,2)
            tick=time.monotonic();torch.manual_seed(0);torch.mps.manual_seed(0)
            with torch.inference_mode():
                latent=vae.encode(torch.from_numpy(wave.T.copy()).to('mps').unsqueeze(0)).latent_dist.mode()
                assert latent.shape==(1,64,645)
                v=vae.decode(latent).sample.cpu().clamp(-1,1).squeeze(0).numpy().T
                pred=model.inference_flow(latent.transpose(1,2),row['prompt'],audiocond_latents=None,
                    num_inference_steps=10,timesteps=None,guidance_scale=1.,duration=30,seed=0,
                    disable_progress=True,num_samples_per_prompt=1,callback_on_step_end=None,solver='Euler')
                s=vae.decode(pred.transpose(2,1)).sample.cpu().clamp(-1,1).squeeze(0).numpy().T
            torch.mps.synchronize()
            assert v.shape==s.shape==(1320960,2) and np.isfinite(v).all() and np.isfinite(s).all()
            files={b:dict(path=d['path'],sha256=d['sha256']) for b,d in download['files'].items()}
            for b,a in [('vae',v),('sonicmaster',s)]:
                p=MEDIA/(sid+'_'+b+'.wav');assert not p.exists();sf.write(p,a,44100,subtype='PCM_16');files[b]=artifact(p)
            rp=DEST/(sid+'-receipt.json');put(rp,dict(utc=now(),sample_id=sid,source_id=row['source_id'],
                official_split='val',device='MPS float32',files=files,seconds=time.monotonic()-tick,
                run_lock=artifact(DEST/'run_lock.json'),download_receipt=artifact(source)))
            done.append(artifact(rp));print(json.dumps(dict(completed=len(done),expected=8,sample_id=sid,seconds=time.monotonic()-tick)),flush=True)
        result=dict(status='COMPLETE',samples=8,receipts=done)
    except BaseException as exc:
        result=dict(status='FAIL',error_type=type(exc).__name__,error=redact(str(exc)),
            traceback=redact(traceback.format_exc()),completed=len(done),receipts=done,automatic_retry=False)
    result.update(utc=now(),wall_s=time.monotonic()-ctx['start'],new_gpu_hours=0,metrics_computed=False,
        peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    put(DEST/'result.json',result)
    record(ctx,'v16_val_extension_mps',[DEST/'result.json',*[p['path'] for p in done]],
        status=result['status'],split='official_val',seed=0)
    print(json.dumps({k:v for k,v in result.items() if k not in ('receipts','traceback')}),flush=True)
    return 0 if result['status']=='COMPLETE' else 3


if __name__=='__main__':raise SystemExit(main())
