"""Prospective Mac device audit; frozen inference recipe and no remote access."""
from common import *
import sys, resource, signal, traceback, importlib.metadata
import numpy as np
import soundfile as sf
import torch
import yaml

device = sys.argv[1]
assert device in ('mps', 'cpu')
ctx = launch('device-pilot-' + device, 'scripts/v14/device_pilot.py', device=device)
lock = mutex('cpu-worker')
dest = OUT / ('device-pilot-' + device)
dest.mkdir()
torch.set_num_threads(2)
os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', HF_DATASETS_OFFLINE='1')
os.environ.pop('PYTORCH_ENABLE_MPS_FALLBACK', None)
assert read(OUT/'prereg-commit.json')['file']['sha256'] == sha(DOCS/'PREREG_v14.md')
assert read(OUT/'new-private-s1/upload-result.json')['status'] == 'blocked'
if device == 'cpu':
    assert read(OUT/'device-pilot-mps/result.json')['status'] == 'blocked'

def deadline(signum, frame):
    raise TimeoutError('Registered 1800 second pilot wall limit')

signal.signal(signal.SIGALRM, deadline)
signal.alarm(1800)
result = {'utc': now(), 'label': 'DEVICE DEVIATION', 'device': device, 'status': 'running',
          'parameters': {'steps': 10, 'solver': 'Euler', 'guidance': 1, 'seed': 0,
                         'seconds': 30, 'transformer_autocast': 'float16', 'vae_text': 'float32'},
          'test_scored': False, 'network': False, 'sources_completed': []}
stage = 'assets'
try:
    from sonic_refine.offline_assets import resolve_offline_assets
    from sonic_panel.metrics import paired_metrics
    manifest = Path('outputs/v5_panel_20261106T025157Z/accounts/lquangnhtt/sc203-frozen-assets-20261106/payload/SC203_ASSETS.json')
    assets = resolve_offline_assets(manifest, OUT/'local-only/device-assets')
    result['asset_manifest'] = artifact(manifest)
    result['versions'] = {name: importlib.metadata.version(name) for name in ['torch','diffusers','transformers','numpy','librosa']}
    spec = read('outputs/v7b_20261107T042646Z/blend-a1/spec.json')
    selected = sorted(spec['rows'], key=lambda r: hashlib.sha256((str(r['source_id'])+'v13-device-audit').encode()).hexdigest())[:8]
    put(dest/'selection.json', {'rows': selected, 'pilot_source_ids': [r['source_id'] for r in selected[:2]], 'prereg': artifact(DOCS/'PREREG_v14.md')})
    sys.path.insert(0, str(Path('vendor/sonicmaster').resolve()))
    from model import TangoFlux
    from safetensors.torch import load_file
    from diffusers import AutoencoderOobleck
    stage = 'model_load'
    config = yaml.safe_load(Path('vendor/sonicmaster/configs/tangoflux_config.yaml').read_text())['model']
    model = TangoFlux(config=config, text_encoder_dir=assets['text'])
    weights = load_file(assets['checkpoint'])
    missing, extra = model.load_state_dict(weights, strict=False)
    assert not extra and all(k.startswith('text_encoder.') for k in missing)
    del weights
    model.to(device).eval().requires_grad_(False)
    original_encode = model.encode_text
    def text_fp32(prompts):
        with torch.autocast(device, enabled=False):
            return original_encode(prompts)
    model.encode_text = text_fp32
    vae = AutoencoderOobleck.from_pretrained(assets['vae'], subfolder='vae', local_files_only=True).to(device).eval().requires_grad_(False)
    result['setup_seconds'] = time.monotonic()-ctx['start']
    base = Path('outputs/v5_panel_20261106T025157Z/b1/download/outputs/v5_panel_20261106T025157Z/b1/panel')
    for row in selected[:2]:
        stop()
        stage = 'inference_' + row['id']
        put(dest/(row['id']+'-intent.json'), {'utc': now(), 'source_id': row['source_id'], 'device': device, 'label': 'DEVICE DEVIATION', 'parameters': result['parameters']})
        inp, sr = sf.read(base/'audio'/row['id']/'input.flac', dtype='float32', always_2d=True)
        assert sr == 44100 and inp.T.shape == (2,1323000)
        if device == 'mps': torch.mps.synchronize()
        started = time.monotonic()
        with torch.inference_mode():
            latent = vae.encode(torch.from_numpy(inp.T.copy()).to(device).unsqueeze(0)).latent_dist.mode().transpose(1,2)
            assert latent.shape == (1,645,64)
            with torch.autocast(device, dtype=torch.float16):
                pred = model.inference_flow(latent, row['prompt'], audiocond_latents=None, num_inference_steps=10, guidance_scale=1, duration=30, seed=0, disable_progress=True, solver='Euler')
            output = vae.decode(pred.float().transpose(1,2)).sample[0].clamp(-1,1).float().cpu().numpy()
        if device == 'mps': torch.mps.synchronize()
        seconds = time.monotonic()-started
        assert output.shape == (2,1320960) and np.isfinite(output).all()
        wavepath = OUT/'local-only'/('device-'+device)/(row['id']+'.npy')
        wavepath.parent.mkdir(parents=True, exist_ok=True)
        with wavepath.open('xb') as stream: np.save(stream, output, allow_pickle=False)
        stage = 'metric_' + row['id']
        target, sr = sf.read(base/'audio'/row['id']/'target.flac', dtype='float32', always_2d=True)
        local = paired_metrics(output, target.T[:,:1320960])
        t4path = base/'baseline'/row['id']/'audio.npy'
        t4 = paired_metrics(np.load(t4path, allow_pickle=False), target.T[:,:1320960])
        tolerance = {'mel_ssim':.005, 'mr_stft':.01, 'lsd':.10}
        delta = {m: abs(local[m]-t4[m]) for m in tolerance}
        item = {'source_id':row['source_id'],'id':row['id'],'seconds':seconds,'rtf':seconds/30,'peak_ram_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'mac':local,'t4':t4,'abs_delta':delta,'tolerances':tolerance,'pass':all(delta[m]<=tolerance[m] for m in tolerance),'waveform':artifact(wavepath),'t4_waveform':artifact(t4path)}
        put(dest/(row['id']+'-result.json'), item)
        result['sources_completed'].append(item)
        print(json.dumps({'source_id':row['source_id'],'device':device,'seconds':seconds,'pass':item['pass'],'abs_delta':delta}), flush=True)
    result['status'] = 'pilot_complete'
    result['equivalence_gate_so_far'] = all(x['pass'] for x in result['sources_completed'])
    result['inference_474_margin_seconds'] = max(x['seconds'] for x in result['sources_completed'])*474*1.25
    result['full_authorized'] = False
    result['next'] = 'Eight-source equivalence and inference/scoring cost required; no automatic full run'
except BaseException as error:
    result.update(status='blocked',stage=stage,error_type=type(error).__name__,reason=redact(str(error)),traceback=redact(traceback.format_exc()))
finally:
    signal.alarm(0)
    result.update(utc_finished=now(),wall_s=time.monotonic()-ctx['start'],cpu_s=time.process_time()-ctx['cpu_start'],peak_ram_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    put(dest/'result.json',result)
    record(ctx,'v14_device_pilot_'+device,[dest/'result.json',dest/'selection.json'] if (dest/'selection.json').exists() else [dest/'result.json'],status=result['status'])
print(json.dumps({k:v for k,v in result.items() if k not in ('sources_completed','traceback')}))
