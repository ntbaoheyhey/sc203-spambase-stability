"""Prospectively authorized 8-source MPS equivalence; no automatic full run."""
from common import *
import sys
import resource
import signal
import traceback
import importlib.metadata
import numpy as np
import soundfile as sf
import torch
import yaml
from threadpoolctl import threadpool_limits
from mps_positional import install


def main():
    ctx = launch('mps-equivalence8', 'scripts/v15/mps_equivalence8.py', device='mps',
        parameters={'steps':10,'solver':'Euler','guidance':1,'seed':0,'seconds':30,
                    'transformer_autocast':'float16','vae_text':'float32','positional':'float32 MPS only'})
    guards = [mutex('sonicmaster-inference'),mutex('heavy-cpu-slot-1'),mutex('heavy-cpu-slot-2')]
    limits = threadpool_limits(limits=1)
    dest = OUT/'mps-equivalence8'
    dest.mkdir(exist_ok=False)
    approval = read(OUT/'r2-authorization/user-approval.json')
    assert approval['permissions']['mps_float32_positional_embedding'] is True
    amendment = approval['amendment']
    assert sha(amendment['path']) == amendment['sha256']
    assert hashlib.sha256(subprocess.check_output(['git','show','HEAD:'+amendment['path']])).hexdigest() == amendment['sha256']
    assert read(OUT/'new-private-s2/verify-result.json')['http_status'] == 403
    assert torch.backends.mps.is_available()
    assert 'AC Power' in subprocess.check_output(['pmset','-g','batt'],text=True)
    torch.set_num_threads(2)
    os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_DATASETS_OFFLINE='1')
    os.environ.pop('PYTORCH_ENABLE_MPS_FALLBACK',None)
    def deadline(signum, frame):
        raise TimeoutError('Registered 1800-second first-two-source pilot wall limit')
    signal.signal(signal.SIGALRM,deadline)
    signal.alarm(1800)
    result = {'utc':now(),'label':'DEVICE DEVIATION','device':'mps','status':'running',
        'parameters':ctx['parameters'],'test_scored':False,'network':False,'sources_completed':[],
        'amendment':amendment,'authorization':artifact(OUT/'r2-authorization/user-approval.json')}
    stage = 'assets'
    try:
        from sonic_refine.offline_assets import resolve_offline_assets
        from sonic_panel.metrics import paired_metrics
        manifest = Path('outputs/v5_panel_20261106T025157Z/accounts/lquangnhtt/sc203-frozen-assets-20261106/payload/SC203_ASSETS.json')
        assets = resolve_offline_assets(manifest,OUT/'local-only/mps-authorized-assets')
        result['asset_manifest'] = artifact(manifest)
        result['versions'] = {n:importlib.metadata.version(n) for n in ['torch','diffusers','transformers','numpy','librosa']}
        spec = read('outputs/v7b_20261107T042646Z/blend-a1/spec.json')
        selected = sorted(spec['rows'],key=lambda r:hashlib.sha256((str(r['source_id'])+'v13-device-audit').encode()).hexdigest())[:8]
        prior = read('outputs/v14_20261107T161546Z/device-pilot-mps/selection.json')
        assert selected == prior['rows']
        put(dest/'selection.json',{'rows':selected,'prior_selection':artifact('outputs/v14_20261107T161546Z/device-pilot-mps/selection.json'),
            'amendment':amendment,'selection_changed':False})
        sys.path.insert(0,str(Path('vendor/sonicmaster').resolve()))
        from model import TangoFlux
        from safetensors.torch import load_file
        from diffusers import AutoencoderOobleck
        original_rope, patch = install()
        result['positional_patch'] = dict(patch,script=artifact('scripts/v15/mps_positional.py'))
        stage = 'model_load'
        config = yaml.safe_load(Path('vendor/sonicmaster/configs/tangoflux_config.yaml').read_text())['model']
        model = TangoFlux(config=config,text_encoder_dir=assets['text'])
        weights = load_file(assets['checkpoint'])
        missing, extra = model.load_state_dict(weights,strict=False)
        assert not extra and all(k.startswith('text_encoder.') for k in missing)
        del weights
        model.to('mps').eval().requires_grad_(False)
        original_encode = model.encode_text
        def text_fp32(prompts):
            with torch.autocast('mps',enabled=False):
                return original_encode(prompts)
        model.encode_text = text_fp32
        vae = AutoencoderOobleck.from_pretrained(assets['vae'],subfolder='vae',local_files_only=True).to('mps').eval().requires_grad_(False)
        torch.mps.synchronize()
        result['setup_seconds'] = time.monotonic()-ctx['start']
        put(dest/'model-ready.json',{'utc':now(),'setup_seconds':result['setup_seconds'],'patch':result['positional_patch']})
        base = Path('outputs/v5_panel_20261106T025157Z/b1/download/outputs/v5_panel_20261106T025157Z/b1/panel')
        for i,row in enumerate(selected):
            stop()
            assert now() < '2026-11-09T00:00:00', 'Session deadline reached'
            unit_started = time.monotonic()
            input_path, target_path = base/'audio'/row['id']/'input.flac', base/'audio'/row['id']/'target.flac'
            t4_path = base/'baseline'/row['id']/'audio.npy'
            put(dest/(row['id']+'-intent.json'),{'utc':now(),'source_id':row['source_id'],'device':'mps',
                'label':'DEVICE DEVIATION','parameters':result['parameters'],'input':artifact(input_path),
                'target':artifact(target_path),'t4':artifact(t4_path)})
            stage = 'inference_'+row['id']
            inp,sr = sf.read(input_path,dtype='float32',always_2d=True)
            assert sr == 44100 and inp.T.shape == (2,1323000)
            torch.mps.synchronize()
            started = time.monotonic()
            with torch.inference_mode():
                latent = vae.encode(torch.from_numpy(inp.T.copy()).to('mps').unsqueeze(0)).latent_dist.mode().transpose(1,2)
                assert latent.shape == (1,645,64)
                with torch.autocast('mps',dtype=torch.float16):
                    pred = model.inference_flow(latent,row['prompt'],audiocond_latents=None,num_inference_steps=10,
                        guidance_scale=1,duration=30,seed=0,disable_progress=True,solver='Euler')
                output = vae.decode(pred.float().transpose(1,2)).sample[0].clamp(-1,1).float().cpu().numpy()
            torch.mps.synchronize()
            inference_seconds = time.monotonic()-started
            assert output.shape == (2,1320960) and np.isfinite(output).all()
            wavepath = OUT/'local-only/mps-equivalence8'/(row['id']+'.npy')
            wavepath.parent.mkdir(parents=True,exist_ok=True)
            with wavepath.open('xb') as stream:
                np.save(stream,output,allow_pickle=False)
            stage = 'metric_'+row['id']
            scoring_start = time.monotonic()
            target,tr = sf.read(target_path,dtype='float32',always_2d=True)
            assert tr == 44100
            local = paired_metrics(output,target.T[:,:1320960])
            t4 = paired_metrics(np.load(t4_path,allow_pickle=False),target.T[:,:1320960])
            tolerance = {'mel_ssim':.005,'mr_stft':.01,'lsd':.10}
            delta = {m:abs(local[m]-t4[m]) for m in tolerance}
            item = {'utc':now(),'source_id':row['source_id'],'id':row['id'],'inference_seconds':inference_seconds,
                'scoring_seconds':time.monotonic()-scoring_start,'unit_seconds':time.monotonic()-unit_started,
                'rtf':inference_seconds/30,'peak_ram_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                'mac':local,'t4':t4,'abs_delta':delta,'tolerances':tolerance,
                'pass':all(delta[m] <= tolerance[m] for m in tolerance),'waveform':artifact(wavepath),'t4_waveform':artifact(t4_path)}
            put(dest/(row['id']+'-result.json'),item)
            result['sources_completed'].append(item)
            print(json.dumps({'source':row['source_id'],'completed':i+1,'pass':item['pass'],'delta':delta,'seconds':item['unit_seconds']}),flush=True)
            if i == 1:
                signal.alarm(0)
        estimate = result['setup_seconds'] + 1.25*237*max(r['inference_seconds']+r['scoring_seconds'] for r in result['sources_completed'])
        result.update(status='equivalence_complete',equivalence_pass=all(r['pass'] for r in result['sources_completed']),
            equivalence_required=8,shard_estimate_hours=estimate/3600,shard_cap_hours=10,
            full_authorized_by_this_script=False,next='Assess 8/8, wall/deadline, power/memory/disk before a separate full-shard launch')
    except BaseException as error:
        result.update(status='blocked',stage=stage,error_type=type(error).__name__,reason=redact(str(error)),traceback=redact(traceback.format_exc()))
    finally:
        signal.alarm(0)
        result.update(utc_finished=now(),wall_s=time.monotonic()-ctx['start'],cpu_s=time.process_time()-ctx['cpu_start'],
            peak_ram_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        put(dest/'result.json',result)
        record(ctx,'v15_mps_equivalence8',[dest/'result.json',*dest.glob('*-result.json')],status=result['status'])
    print(json.dumps({k:v for k,v in result.items() if k not in ('sources_completed','traceback')}),flush=True)


if __name__ == '__main__':
    main()
