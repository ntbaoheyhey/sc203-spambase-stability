"""Bounded offline diagnosis; preserve failed P13 and all historical embeddings."""
import sys
import importlib.util
import inspect
import ast
import types
import contextlib
import signal
import resource
from pathlib import Path

sys.path.insert(0, str(Path('scripts/v12').resolve()))
import independent_learned as old
import numpy as np
import torch
import torch.nn.functional as F
import librosa
import zipfile
import importlib.metadata
spec = importlib.util.spec_from_file_location('v14_common', 'scripts/v14/common.py')
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def definitions(source, names, namespace):
    tree = ast.parse(source)
    nodes = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes} == set(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), 'pinned_clap_diagnostic', 'exec'), namespace)


def main():
    ctx = c.launch('clap-diagnosis-v2', 'scripts/v14/diagnose_clap_v2.py')
    lock = c.mutex('cpu-worker')
    resource.setrlimit(resource.RLIMIT_CPU, (3600, 3610))
    signal.signal(signal.SIGXCPU, lambda *_: (_ for _ in ()).throw(TimeoutError('3600 CPU second budget')))
    torch.set_num_threads(2)
    dest = c.OUT / 'clap-diagnosis-v2'
    dest.mkdir()
    result = {'utc': c.now(), 'P13': 'FAIL', 'tolerance': 1e-4, 'cause': 'unknown',
              'no_network': True, 'test_scored': False, 'cache_changed': False,
              'plan': 'Fixed v12 mismatch; three pinned original-path CPU repetitions, one independent v12 path, one float64 diagnostic. No parameter selection.'}
    try:
        prior = old.CONT / 'learned-clap-blocker.json'
        mismatch = c.read(prior)['result']
        row = next(r for r in c.read(old.OUT / 'pilot-rows.json') if r['source_id'] == mismatch['source_id'])
        inp, baseline, target = old.waves(row)
        wave, receipt = old.candidate(inp, baseline, float(mismatch['role']), row)
        expected = np.load(receipt.with_suffix('.npy'), allow_pickle=False)
        pin = next(r for r in c.read(old.CONT / 'metric-download-complete.json')['models'] if 'clap' in r['repo'])
        checkpoint = Path(pin['data']['path'])
        assert c.sha(checkpoint) == pin['expected_sha256']
        result.update(source_id=row['source_id'], role=mismatch['role'], prior=c.artifact(prior),
                      checkpoint=c.artifact(checkpoint), expected=c.artifact(receipt.with_suffix('.npy')),
                      versions={n: importlib.metadata.version(n) for n in ['torch', 'numpy', 'librosa', 'soxr', 'scipy']},
                      source_audio_shape=list(wave.shape), source_rate=44100, resampler='librosa/soxr_hq to 48000',
                      dtype='float32 neural operators; float64 external crop normalization/mean',
                      crop_order=[0, 1, 2], crop_samples=480000, batch_size=3,
                      wheel=c.artifact(old.wheel('laion_clap')))
        c.put(dest / 'plan.json', result)
        score, coverage = old.load_clap(checkpoint)
        closed = inspect.getclosurevars(score).nonlocals
        branch, projection = closed['branch'], closed['projection']
        ns = {'torch': torch, 'np': np, 'F': F, 'suppress': contextlib.suppress}
        z = zipfile.ZipFile(old.wheel('laion_clap'))
        definitions(z.read('laion_clap/training/data.py').decode(), ['int16_to_float32', 'float32_to_int16'], ns)
        definitions(z.read('laion_clap/training/data.py').decode(), ['get_audio_features'], ns)
        definitions(z.read('laion_clap/clap_module/model.py').decode(), ['get_audio_embedding'], ns)
        definitions(z.read('laion_clap/hook.py').decode(), ['get_audio_embedding_from_data'], ns)
        config = c.json.loads(z.read('laion_clap/clap_module/model_configs/HTSAT-base.json'))
        z.close()

        class AudioOnly(torch.nn.Module):
            def __init__(self):
                super().__init__()
                self.audio_branch, self.audio_projection = branch, projection

            def encode_audio(self, inputs, device):
                dtype = next(self.audio_branch.parameters()).dtype
                inputs = dict(inputs, waveform=inputs['waveform'].to(dtype=dtype))
                return self.audio_branch(inputs, device=device)

        AudioOnly.get_audio_embedding = ns['get_audio_embedding']
        model = AudioOnly().eval().requires_grad_(False)
        hook = types.SimpleNamespace(model=model, enable_fusion=False, model_cfg=config)
        hook.get_audio_embedding_from_data = types.MethodType(ns['get_audio_embedding_from_data'], hook)
        from sonic_panel.metrics import clap_embedding
        original = []
        for index in range(3):
            c.stop()
            with torch.inference_mode():
                emb = clap_embedding(hook, wave)
            original.append(emb)
            path = dest / ('original-' + str(index) + '.json')
            c.put(path, {'embedding': emb.tolist(), 'abs_error_vs_cached_t4': float(np.max(abs(emb - expected)))})
            print('original', index, 'error', float(np.max(abs(emb - expected))), flush=True)
        mono = librosa.resample(wave.astype(np.float32).mean(0), orig_sr=44100, target_sr=48000, res_type='soxr_hq')
        independent = score(mono)
        result.update(coverage=coverage, repetitions=3,
                      original_bitwise_deterministic=all(np.array_equal(original[0], e) for e in original[1:]),
                      original_errors=[float(np.max(abs(e - expected))) for e in original],
                      independent_original_error=float(np.max(abs(independent - original[0]))),
                      independent_cache_error=float(np.max(abs(independent - expected))),
                      crop_padding_samples=3 * 480000 - len(mono),
                      original_recipe_scope='Pinned upstream hook, get_audio_features, model get_audio_embedding, HTSAT and projection. Text tower omitted; same audio checkpoint. CPU, not the unavailable historical T4 device.')
        try:
            model.double()
            with torch.inference_mode():
                arbiter = clap_embedding(hook, wave)
            result['float64_arbiter'] = {'status': 'complete', 'cache_error': float(np.max(abs(arbiter - expected))),
                                        'original_error': float(np.max(abs(arbiter - original[0]))),
                                        'scope': 'Shared architecture/weights and torch operations; double precision numerical arbiter, not independent model.'}
            c.put(dest / 'float64.json', {'embedding': arbiter.tolist(), **result['float64_arbiter']})
        except Exception as exc:
            result['float64_arbiter'] = {'status': 'blocked', 'reason': c.redact(str(exc)), 'error_type': type(exc).__name__}
        result['cause'] = 'suspected' if result['original_bitwise_deterministic'] and result['independent_original_error'] < 1e-7 else 'unknown'
        result['interpretation'] = 'CPU paths and determinism can isolate preprocessing, but do not identify the historical T4 numerical cause. P13 remains FAIL; no cache repair or tolerance change.'
        result['status'] = 'diagnosis_complete'
    except Exception as exc:
        result.update(status='blocked', error_type=type(exc).__name__, reason=c.redact(str(exc)))
    result.update(utc_finished=c.now(), cpu_s=c.time.process_time() - ctx['cpu_start'], wall_s=c.time.monotonic() - ctx['start'])
    c.put(dest / 'result.json', result)
    c.record(ctx, 'v14_clap_diagnosis_v2', [dest / 'result.json'], status=result['status'])
    print(c.json.dumps(result, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
