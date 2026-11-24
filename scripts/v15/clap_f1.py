"""CPU CLAP v2 on the locked F1 grid, bounded prospectively by CPU timing."""
import sys
import importlib.util
import time
from pathlib import Path
import numpy as np
import torch
import librosa
sys.path.insert(0, str(Path('scripts/v12').resolve()))
import independent_learned as old
spec = importlib.util.spec_from_file_location('v15_common', 'scripts/v15/common.py')
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
spec2 = importlib.util.spec_from_file_location('hf_independent', 'scripts/v15/clap_independent_repair1.py')
hf = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(hf)


def main():
    ctx = c.launch('clap-f1', 'scripts/v15/clap_f1.py', parameters={'threads': 2, 'seed': 15007, 'cpu_limit_seconds': 10800})
    guard = c.mutex('clap-cpu')
    slot = c.mutex('heavy-cpu-slot-1')
    torch.set_num_threads(2)
    torch.manual_seed(15007)
    np.random.seed(15007)
    root = Path('outputs/v5_panel_20261106T025157Z/b2')
    sweep = c.read(root / 'sweep-spec.json')
    active = c.read(root / 'active-run.json')
    assert active['status'] == 'COMPLETE'
    carry_path = Path(active['evidence']) / 'b2-carry.json'
    carry = c.read(carry_path)
    assert c.sha(carry_path) == c.read(active['verification'])['carry_sha256']
    records = {(r['run_id'], r['id']): r for r in carry['records']}
    core = c.read(c.OUT / 'clap-v2/core-result.json')
    cost = core['cpu_s'] / core['unique_waveforms_computed']
    unique = sorted([r for r in sweep['runs'] if not r['repeat']], key=lambda r: r['run_id'])
    estimate = 1.25 * cost * 64 * len(unique)
    if estimate > 10800:
        unique = sorted(unique, key=lambda r: c.hashlib.sha256((r['run_id'] + 'v15-f1-clap-subset').encode()).hexdigest())[:6]
    dest = c.OUT / 'clap-v2/f1'
    dest.mkdir()
    plan = c.read(c.OUT / 'clap-v2/core-plan.json')
    selected_sources = set(map(str, plan['independent_sources']))
    rows = sorted(sweep['rows'], key=lambda r: str(r['source_id']))
    c.put(dest / 'plan.json', {'utc': c.now(), 'selection_rule': 'all 48 if 1.25 * measured CPU projection <= 3 CPU hours; otherwise preregistered hash subset',
                              'projected_cpu_seconds_48': estimate, 'selected_runs': [r['run_id'] for r in unique],
                              'sources': [r['source_id'] for r in rows], 'core_timing': c.artifact(c.OUT / 'clap-v2/core-result.json'),
                              'sweep': c.artifact(root / 'sweep-spec.json'), 'independent_sources': list(plan['independent_sources']),
                              'tolerance': 1e-4, 'no_new_inference_or_selection': True})
    checkpoint = Path(plan['checkpoint']['path'])
    assert c.sha(checkpoint) == plan['checkpoint']['sha256']
    score, coverage = old.load_clap(checkpoint)
    model, extractor, hf_coverage = hf.load_hf(checkpoint)
    c.put(dest / 'coverage.json', {'upstream': coverage, 'different_implementation': hf_coverage})
    arrays, all_checks, artifact_list = [], [], []
    for run in unique:
        values, checks, waves = [], [], []
        for row in rows:
            c.stop()
            assert time.process_time() - ctx['cpu_start'] < 10800, 'F1 CPU budget reached'
            record = records[(run['run_id'], row['id'])]
            rel, expected = next((p, h) for p, h in record['artifacts'].items() if p.endswith('/audio.npy'))
            attempt = record['attempt_id']
            path = root / 'downloads' / attempt / 'outputs' / 'v5_panel_20261106T025157Z/b2' / attempt / rel
            assert c.sha(path) == expected == record['output_sha256']
            wave = np.load(path, allow_pickle=False)
            assert wave.shape == (2, 1320960) and np.isfinite(wave).all()
            mono = librosa.resample(wave.astype(np.float32).mean(0), orig_sr=44100, target_sr=48000, res_type='soxr_hq')
            value = score(mono)
            values.append(value)
            waves.append({'source_id': row['source_id'], 'waveform': {'path': str(path), 'sha256': expected}})
            if str(row['source_id']) in selected_sources:
                independent = hf.embedding(model, extractor, wave)
                error = float(np.max(np.abs(independent - value)))
                check = {'source_id': row['source_id'], 'run_id': run['run_id'], 'abs_error': error, 'pass': error <= 1e-4}
                checks.append(check)
                # Any failure is retained; never switch sources/tolerance.
                if error > 1e-4:
                    c.put(dest / 'independent-blocker.json', {'utc': c.now(), 'check': check, 'P13v2_F1': 'FAIL'})
                    raise ValueError('F1 independent CLAP mismatch; stop branch')
        path = dest / (run['run_id'] + '.npy')
        with path.open('xb') as stream:
            np.save(stream, np.asarray(values), allow_pickle=False)
        receipt = dest / (run['run_id'] + '-receipt.json')
        c.put(receipt, {'utc': c.now(), 'run_id': run['run_id'], 'embedding': c.artifact(path),
                        'waveforms': waves, 'independent_checks': checks})
        arrays.append(np.asarray(values))
        all_checks.extend(checks)
        artifact_list.append(c.artifact(receipt))
        print('F1 CPU CLAP', len(arrays), '/', len(unique), run['run_id'], flush=True)
    path = dest / 'embeddings.npz'
    with path.open('xb') as stream:
        np.savez_compressed(stream, embeddings=np.asarray(arrays), runs=np.array([r['run_id'] for r in unique]),
                            source_ids=np.array([r['source_id'] for r in rows]))
    c.put(dest / 'result.json', {'utc': c.now(), 'status': 'complete', 'configurations': len(unique), 'sources': 64,
                                'embeddings': c.artifact(path), 'independent_checks': all_checks,
                                'independent_fraction': len(all_checks) / (64 * len(unique)),
                                'P13v2_F1_embedding': 'PASS', 'cpu_s': time.process_time() - ctx['cpu_start'],
                                'wall_s': time.monotonic() - ctx['start'], 'receipts': artifact_list})
    c.record(ctx, 'v15_clap_f1', [dest / 'result.json', dest / 'plan.json', path])


if __name__ == '__main__':
    main()
