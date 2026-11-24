"""Fixed TRAIN separate/restore/residual adaptation; no quality metric or tuning."""
import importlib.metadata
import importlib.util
from fractions import Fraction
import json
import os
from pathlib import Path
import random
import sys
import time
import urllib.request


def segment_record(value):
    if value is None:
        return None
    if isinstance(value, Fraction):
        return dict(seconds=float(value),numerator=value.numerator,denominator=value.denominator)
    return dict(seconds=float(value))


def main(spec):
    assert (Path('/')/'kaggle/input').is_dir()
    started = time.perf_counter()
    from src.lanes.c4.eval.extractors import sha, mounted, prepare_runtime
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    os.environ['CUDA_VISIBLE_DEVICES'] = '0'
    pin = json.loads(Path('src/lanes/c4/eval/separator_pins.json').read_text())
    bundle = json.loads(Path('src/lanes/c4/eval/separator_sources.json').read_text())
    _, runtime = prepare_runtime(pin, bundle)
    import numpy as np
    import torch
    import torchaudio
    import soundfile as sf
    import yaml
    from demucs.pretrained import get_model
    from demucs.apply import apply_model
    torch.set_num_threads(2); random.seed(0); np.random.seed(0); torch.manual_seed(0)
    assert torch.cuda.device_count() == 1 and 'T4' in torch.cuda.get_device_name(0)
    separator = get_model('htdemucs').to('cuda:0').eval()
    bsr_pin = json.loads(Path('src/lanes/c4/baselines/msr_bsrnn_pins.json').read_text())
    base = Path('src/lanes/c4/baselines/vendor/msrkit')
    for row in bsr_pin['source_files']:
        assert sha(base/row['path']) == row['sha256']
    assert sha(base/'config.yaml') == bsr_pin['config_sha256']
    assert yaml.safe_load((base/'config.yaml').read_text())['model']['params'] == bsr_pin['params']
    out = Path('c4-sep-bsr-smoke'); out.mkdir(exist_ok=False)
    checkpoint = out/'Vocals.pth'
    url = 'https://huggingface.co/'+bsr_pin['model_repo']+'/resolve/'+bsr_pin['model_revision']+'/'+bsr_pin['checkpoint']['filename']
    with urllib.request.urlopen(url, timeout=120) as response, checkpoint.open('xb') as stream:
        count = 0
        while chunk := response.read(1048576):
            count += len(chunk); assert count <= bsr_pin['checkpoint']['bytes']; stream.write(chunk)
    assert sha(checkpoint) == bsr_pin['checkpoint']['sha256'] and count == bsr_pin['checkpoint']['bytes']
    sys.path.insert(0, str(base.resolve()))
    # The separator bundle contains a regular package named models. Load the
    # unchanged MSR file by its pinned path so that Python cannot choose it.
    module_spec = importlib.util.spec_from_file_location('c4_msr_melrnn', base/'models/MelRNN.py')
    module = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(module)
    MelRNN = module.MelRNN
    for name in ['modules.generator.RNNBlock','modules.spectral_ops']:
        Path(sys.modules[name].__file__).resolve().relative_to(base.resolve())
    restorer = MelRNN(**bsr_pin['params'])
    restorer.load_state_dict(torch.load(checkpoint, map_location='cpu', weights_only=True), strict=True)
    restorer = restorer.to('cuda:0').eval()
    torch.cuda.synchronize(); setup_s = time.perf_counter()-started
    torch.cuda.reset_peak_memory_stats()
    resample = dict(lowpass_filter_width=6, rolloff=.99, resampling_method='sinc_interp_hann')
    rows = []
    for entry in spec['entries']:
        assert entry['official_split'] == 'train'
        original = entry['arms']['X']; source = mounted(original['path'], original['sha256'])
        audio, sr = sf.read(source, dtype='float32', always_2d=True)
        assert sr == 44100 and audio.shape == (1323000, 2) and np.isfinite(audio).all()
        wave = torch.from_numpy(audio[:1320960].T.copy()).to('cuda:0')
        ref = wave.mean(0); mean, std = ref.mean(), ref.std(); assert std > 0
        torch.cuda.synchronize(); tick = time.perf_counter()
        with torch.inference_mode():
            stems = apply_model(separator, ((wave-mean)/std)[None], device='cuda:0',
                shifts=1, split=True, overlap=.25, progress=False, num_workers=0)[0]
            stems = stems*std+mean
            vocal = stems[separator.sources.index('vocals')]
        torch.cuda.synchronize(); separation_s = time.perf_counter()-tick
        accompaniment = wave-vocal
        identity_error = float((vocal.double()+accompaniment.double()-wave.double()).abs().max().item())
        assert identity_error <= 1e-6
        input48 = torchaudio.functional.resample(vocal, sr, 48000, **resample)
        torch.cuda.synchronize(); tick = time.perf_counter()
        with torch.inference_mode():
            restored48 = restorer(input48)
        torch.cuda.synchronize(); restoration_s = time.perf_counter()-tick
        assert restored48.shape == input48.shape and torch.isfinite(restored48).all()
        restored = torchaudio.functional.resample(restored48, 48000, sr, **resample)
        assert restored.shape[-1] >= wave.shape[-1]
        restored = restored[:, :wave.shape[-1]]
        mixture = restored+accompaniment
        outputs = {}
        for label, value in [('vocal_before',vocal),('vocal_after',restored),('accompaniment',accompaniment),
                             ('separator_identity',vocal+accompaniment),('restored_mixture',mixture)]:
            assert value.shape == wave.shape and torch.isfinite(value).all()
            target = out/(entry['source_id']+'-'+label+'.wav'); array = value.detach().cpu().numpy().T
            sf.write(target, array, sr, subtype='FLOAT')
            readback, rr = sf.read(target, dtype='float32', always_2d=True)
            assert rr == sr and np.array_equal(readback, array)
            outputs[label] = dict(path=target.name, sha256=sha(target), frames=len(array), sample_rate=sr, channels=2)
        rows.append(dict(source_id=entry['source_id'], input_pin=original, evaluated_frames=1320960,
            separation_s=separation_s, restoration_s=restoration_s, identity_max_error=identity_error, outputs=outputs))
        print('C4_SEP_BSR', entry['source_id'], flush=True)
    result = dict(status='COMPLETE_C4_SEP_BSR_SMOKE', all_pass=True, source_hashes=spec['source_hashes'], rows=rows,
        separator=dict(name='htdemucs', version=importlib.metadata.version('demucs'), weights=pin['demucs_checkpoints'],
            shifts=1, overlap=.25, split=True,
            segments=[segment_record(getattr(m, 'segment', None)) for m in getattr(separator, 'models', [separator])], seed=0,
            normalization='author CLI mono-mean/std, inverted after separation', native_vocal=True),
        bsr_checkpoint=bsr_pin['checkpoint'], bsr_config=bsr_pin['params'], resample=resample,
        runtime=runtime, setup_s=setup_s, wall_s=time.perf_counter()-started,
        gpu=torch.cuda.get_device_name(0), used_gpus=1, gpu_h=None,
        gpu_hours_scope='One visible T4; full Kaggle reservation duration unavailable',
        peak_allocated_bytes=torch.cuda.max_memory_allocated(), peak_reserved_bytes=torch.cuda.max_memory_reserved(),
        tf32=dict(matmul=torch.backends.cuda.matmul.allow_tf32,cudnn=torch.backends.cudnn.allow_tf32),
        metric_calls=0, training_steps=0, official_split='train', author_benchmark_reproduction='NOT_VALIDATED',
        restorer_import='Unchanged pinned MelRNN.py loaded by explicit file path; dependency origins checked',
        scope='C4 native-tensor vocal-only residual adaptation; not full CUP ensemble/eight-stem or Demucs export CLI')
    (out/'result.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
