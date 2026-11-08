"""Different CLAP implementation: Transformers audio encoder + NumPy frontend."""
import ast
import csv
import importlib.util
import re
import sys
import time
from pathlib import Path

import librosa
import numpy as np
import torch
import torch.nn.functional as F
import transformers
from transformers import ClapAudioConfig, ClapAudioModelWithProjection, ClapFeatureExtractor

sys.path.insert(0, str(Path('scripts/v12').resolve()))
import independent_learned as old
spec = importlib.util.spec_from_file_location('v15_common', 'scripts/v15/common.py')
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
sys.path.insert(0, str(Path('src').resolve()))
from sonic_panel.v7b_analysis import GramFrechet


def load_hf(checkpoint):
    conversion = Path(transformers.__file__).parent / 'models/clap/convert_clap_original_pytorch_to_hf.py'
    tree = ast.parse(conversion.read_text())
    nodes = [n for n in tree.body if
             (isinstance(n, ast.FunctionDef) and n.name == 'rename_state_dict') or
             (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'KEYS_TO_MODIFY_MAPPING' for t in n.targets))]
    assert len(nodes) == 2
    namespace = {'re': re}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), 'published_hf_conversion', 'exec'), namespace)
    config = ClapAudioConfig(patch_embeds_hidden_size=128, depths=[2, 2, 12, 2],
                             hidden_size=1024, projection_dim=512, enable_fusion=False)
    model = ClapAudioModelWithProjection(config).eval().requires_grad_(False)
    raw = torch.load(checkpoint, map_location='cpu', weights_only=False)
    raw = raw.get('state_dict', raw)
    raw = {k.removeprefix('module.'): v for k, v in raw.items()}
    audio = {k: v for k, v in raw.items() if k.startswith(('audio_branch.', 'audio_projection.'))}
    renamed = namespace['rename_state_dict'](audio)
    expected = model.state_dict()
    unused = sorted(set(renamed) - set(expected))
    # Fixed Fourier/mel frontend is replaced by independent NumPy; classification
    # head is not in the embedding path. Nothing used by HF is randomly initialized.
    allowed_unused = ('audio_model.audio_encoder.spectrogram_extractor.',
                      'audio_model.audio_encoder.logmel_extractor.',
                      'audio_model.audio_encoder.tscam_conv.',
                      'audio_model.audio_encoder.head.')
    assert all(k.startswith(allowed_unused) or k.endswith('.attn_mask') for k in unused), unused
    mask_checks = []
    for key in unused:
        if not key.endswith('.attn_mask'):
            continue
        layer = model.get_submodule(key.removesuffix('.attn_mask'))
        mask = layer.get_attn_mask(*layer.input_resolution, torch.float32, torch.device('cpu'))
        assert torch.equal(mask, renamed[key]), key
        mask_checks.append({'tensor': key, 'regenerated_exact': True})
    selected = {k: v for k, v in renamed.items() if k in expected}
    assert set(selected) == set(expected), sorted(set(expected) - set(selected))
    model.load_state_dict(selected, strict=True)
    assert all(torch.equal(model.state_dict()[k], v) for k, v in selected.items())
    extractor = ClapFeatureExtractor(frequency_min=50, frequency_max=14000,
                                     truncation='rand_trunc', padding='pad')
    coverage = {'implementation': 'transformers.ClapAudioModelWithProjection',
                'version': transformers.__version__, 'conversion_sha256': c.sha(conversion),
                'audio_tensors_original': len(audio), 'loaded_tensors': len(selected),
                'unused_tensors': unused, 'strict_state_dict': True, 'attention_masks': mask_checks,
                'exact_tensor_copy': True, 'frontend': 'ClapFeatureExtractor independent NumPy STFT/Slaney mel',
                'frequency_min': 50, 'frequency_max': 14000, 'config': config.to_dict()}
    return model, extractor, coverage


def embedding(model, extractor, wave):
    mono = librosa.resample(wave.astype(np.float32).mean(0), orig_sr=44100,
                            target_sr=48000, res_type='soxr_hq')
    crops = np.zeros((3, 480000), np.float32)
    for i in range(3):
        a = mono[i * 480000:(i + 1) * 480000]
        crops[i, :len(a)] = a
    quantized = ((np.clip(crops, -1, 1) * 32767).astype(np.int16) / 32767.).astype(np.float32)
    features = extractor(list(quantized), sampling_rate=48000, return_tensors='pt',
                         truncation='rand_trunc', padding='pad')
    with torch.inference_mode():
        values = F.normalize(model(**features).audio_embeds, dim=-1).numpy().astype(np.float64)
    return (values / np.linalg.norm(values, axis=1, keepdims=True)).mean(0)


def main():
    ctx = c.launch('clap-independent-repair1', 'scripts/v15/clap_independent_repair1.py', parameters={'threads': 2, 'seed': 15007})
    guard = c.mutex('clap-cpu')
    slot = c.mutex('heavy-cpu-slot-1')
    torch.set_num_threads(2)
    torch.manual_seed(15007)
    np.random.seed(15007)
    dest = c.OUT / 'clap-v2/independent-repair1'
    dest.mkdir()
    plan = c.read(c.OUT / 'clap-v2/core-plan.json')
    checkpoint = Path(plan['checkpoint']['path'])
    assert c.sha(checkpoint) == plan['checkpoint']['sha256']
    model, extractor, coverage = load_hf(checkpoint)
    c.put(dest / 'model-coverage.json', coverage)
    selected = {str(s) for s in plan['independent_sources']}
    rows = [r for r in sorted(c.read(old.OUT / 'pilot-rows.json'), key=lambda r: str(r['source_id']))
            if str(r['source_id']) in selected]
    assert len(rows) == 7
    alphas = [0, .25, .5, .75, 1, 1.25]
    hf_all, cpu_all, checks = [], [], []
    for row in rows:
        c.stop()
        inp, base, target = old.waves(row)
        receipt = c.read(c.OUT / 'clap-v2' / (row['id'] + '-receipt.json'))
        values = [embedding(model, extractor, old.candidate(inp, base, a, row)[0]) for a in alphas]
        values.append(values[alphas.index(receipt['m3_alpha'])].copy())
        values.append(embedding(model, extractor, target))
        values = np.asarray(values)
        previous = np.load(receipt['embedding']['path'], allow_pickle=False)
        assert c.sha(receipt['embedding']['path']) == receipt['embedding']['sha256']
        path = dest / (row['id'] + '-hf.npy')
        with path.open('xb') as stream:
            np.save(stream, values, allow_pickle=False)
        errors = np.max(np.abs(values - previous), axis=1)
        for method, error in zip(plan['methods'], errors):
            checks.append({'source_id': row['source_id'], 'method': method,
                           'max_abs_error': float(error), 'pass': bool(error <= 1e-4)})
        hf_all.append(values)
        cpu_all.append(previous)
        print('Independent CLAP', row['id'], float(errors.max()), flush=True)
        if errors.max() > 1e-4:
            c.put(dest / 'result.json', {'utc': c.now(), 'P13v2': 'FAIL', 'reason': 'embedding tolerance exceeded; branch stopped',
                                        'checks': checks, 'tolerance': 1e-4, 'completed_sources': len(hf_all),
                                        'planned_sources': 7, 'historical_P13': 'FAIL'})
            c.record(ctx, 'v15_clap_independent_repair1', [dest / 'result.json', dest / 'model-coverage.json'], status='failed')
            return
    hf_all, cpu_all = np.asarray(hf_all), np.asarray(cpu_all)
    fad_checks = []
    for i, name in enumerate(plan['methods'][:-1]):
        a = GramFrechet(hf_all[:, i], hf_all[:, -1])(np.arange(7))
        b = GramFrechet(cpu_all[:, i], cpu_all[:, -1])(np.arange(7))
        fad_checks.append({'method': name, 'HF': float(a), 'upstream_CPU': float(b),
                           'abs_error': float(abs(a - b)), 'pass': bool(abs(a - b) <= 1e-4)})
    passed = all(x['pass'] for x in checks + fad_checks)
    c.put(dest / 'result.json', {'utc': c.now(), 'P13v2': 'PASS' if passed else 'FAIL',
                                'checks': checks, 'fad_checks': fad_checks, 'tolerance': 1e-4,
                                'completed_sources': 7, 'source_fraction': 7 / 64,
                                'historical_P13': 'FAIL', 'independent_arithmetic': 'pending',
                                'wall_s': time.monotonic() - ctx['start']})
    c.record(ctx, 'v15_clap_independent_repair1', [dest / 'result.json', dest / 'model-coverage.json'],
             status='complete' if passed else 'failed')


if __name__ == '__main__':
    main()
