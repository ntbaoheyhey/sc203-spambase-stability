"""Two fixed TRAIN inputs through the public MSR vocal BSRNN on one T4."""
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import sys
import time
import urllib.request


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda:stream.read(1048576), b''): digest.update(chunk)
    return digest.hexdigest()


def main(spec):
    assert (Path('/')/'kaggle/input').is_dir()
    started = time.perf_counter()
    for name,digest in spec['source_hashes'].items(): assert sha(name) == digest
    # Restrict execution to one physical T4; report the full reservation separately.
    os.environ['CUDA_VISIBLE_DEVICES'] = '0'
    import numpy as np
    import torch
    import torchaudio
    import soundfile as sf
    import yaml
    torch.set_num_threads(2)
    torch.manual_seed(0)
    assert torch.cuda.is_available() and torch.cuda.device_count() == 1
    assert 'T4' in torch.cuda.get_device_name(0)
    out = Path('c4-bsrnn-smoke');out.mkdir(exist_ok=False)
    pins = json.loads(Path('src/lanes/c4/baselines/msr_bsrnn_pins.json').read_text())
    base = Path('src/lanes/c4/baselines/vendor/msrkit')
    assert sha(base/'config.yaml') == pins['config_sha256']
    config = yaml.safe_load((base/'config.yaml').read_text())
    assert config['model']['name'] == 'MelRNN' and config['model']['params'] == pins['params']
    for row in pins['source_files']: assert sha(base/row['path']) == row['sha256']
    checkpoint = out/'Vocals.pth'
    url = 'https://huggingface.co/'+pins['model_repo']+'/resolve/'+pins['model_revision']+'/'+pins['checkpoint']['filename']
    with urllib.request.urlopen(url,timeout=120) as response,checkpoint.open('xb') as stream:
        total = 0
        while chunk := response.read(1048576):
            total += len(chunk);assert total <= pins['checkpoint']['bytes']
            stream.write(chunk)
    assert checkpoint.stat().st_size == pins['checkpoint']['bytes'] and sha(checkpoint) == pins['checkpoint']['sha256']
    sys.path.insert(0,str(base.resolve()))
    from models.MelRNN import MelRNN
    model = MelRNN(**pins['params'])
    model.load_state_dict(torch.load(checkpoint,map_location='cpu',weights_only=True),strict=True)
    model = model.to('cuda:0').eval()
    torch.cuda.synchronize()
    setup_s = time.perf_counter()-started
    torch.cuda.reset_peak_memory_stats()
    results = []
    resample = dict(lowpass_filter_width=6,rolloff=.99,resampling_method='sinc_interp_hann')
    for entry in spec['entries']:
        assert entry['official_split'] == 'train'
        pin = entry['arms']['X']
        hits = [p for p in (Path('/')/'kaggle/input').rglob(pin['path']) if p.is_file() and sha(p)==pin['sha256']]
        assert len(hits) == 1
        audio,sr = sf.read(hits[0],dtype='float32',always_2d=True)
        assert sr == 44100 and audio.shape == (pin['frames'],2) and np.isfinite(audio).all()
        input48 = torchaudio.functional.resample(torch.from_numpy(audio.T.copy()),sr,48000,**resample)
        x = input48.to('cuda:0')
        torch.cuda.synchronize();tick=time.perf_counter()
        with torch.inference_mode(): y = model(x)
        torch.cuda.synchronize();inference_s=time.perf_counter()-tick
        assert y.shape == x.shape and torch.isfinite(y).all()
        native = y.cpu()
        rendered = torchaudio.functional.resample(native,48000,sr,**resample)
        assert rendered.shape[-1] >= pin['frames']
        rendered = rendered[:,:pin['frames']]
        # This is a predicted vocal stem, not a whole-mixture restoration score.
        target = out/(entry['source_id']+'-vocal-48k.wav')
        sf.write(target,native.numpy().T,48000,subtype='FLOAT')
        target44 = out/(entry['source_id']+'-vocal-44100.wav')
        sf.write(target44,rendered.numpy().T,sr,subtype='FLOAT')
        results.append(dict(source_id=entry['source_id'],input_sha256=pin['sha256'],
            input_frames=pin['frames'],native_frames=native.shape[-1],inference_s=inference_s,
            output_finite=True,channels=2,single_t4=True,
            files=[dict(path=p.name,sha256=sha(p),bytes=p.stat().st_size) for p in [target,target44]]))
        del x,y,native,rendered
    torch.cuda.synchronize()
    receipt = dict(status='COMPLETE_C4_BSRNN_SMOKE',all_pass=True,source_hashes=spec['source_hashes'],
        checkpoint=pins['checkpoint'],model_revision=pins['model_revision'],params=pins['params'],
        source_commit=pins['commit'],results=results,setup_s=setup_s,wall_s=time.perf_counter()-started,
        gpu_h=None,gpu_hours_scope='Kaggle may reserve two T4s; one CUDA device used, reservation elapsed unavailable',
        gpu=torch.cuda.get_device_name(0),used_gpus=1,
        peak_allocated_bytes=torch.cuda.max_memory_allocated(),peak_reserved_bytes=torch.cuda.max_memory_reserved(),
        python=platform.python_version(),packages={n:importlib.metadata.version(n) for n in ['torch','torchaudio','numpy','librosa','einops']},
        resample=resample,output_semantics='Predicted vocal stem; no mixture quality claim',
        author_benchmark_reproduction='NOT_VALIDATED',metric_calls=0,training_steps=0,official_split='train')
    (out/'result.json').write_text(json.dumps(receipt,indent=2)+'\n')
