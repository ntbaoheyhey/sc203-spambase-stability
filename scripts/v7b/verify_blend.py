"""Independently reconstruct blend waveforms and verify their metric receipts."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import io
from pathlib import Path

import numpy as np

from sonic_panel.analysis import DIRECTIONS, METRICS
from sonic_panel.b0 import SAMPLES
from sonic_panel.metrics import frechet_distance, paired_metrics
from sonic_panel.v7b_analysis import PAIRED
from sonic_refine.common import now, read_json, sha, write_json
from sonic_refine.data import load_audio

ROOT = Path('outputs/v5_panel_20261106T025157Z')
B1 = ROOT / 'b1/download/outputs' / ROOT.name / 'b1/panel'


def local_job(job):
    row, out, spec_sha = job
    path = out / 'local-blends' / (row['id'] + '.json')
    if path.exists():
        previous = read_json(path)
        assert previous['spec_sha256'] == spec_sha
        return previous
    source = load_audio(B1 / 'audio' / row['id'] / 'input.flac')[:, :SAMPLES]
    target = load_audio(B1 / 'audio' / row['id'] / 'target.flac')[:, :SAMPLES]
    baseline = np.load(B1 / 'baseline' / row['id'] / 'audio.npy', allow_pickle=False)
    records = []
    for alpha in [0, 0.25, 0.5, 0.75, 1, 1.25]:
        audio = source + np.float32(alpha) * (baseline - source)
        stream = io.BytesIO()
        np.save(stream, audio, allow_pickle=False)
        records.append({'alpha': alpha, 'metrics': paired_metrics(audio, target),
                        'audio_npy_sha256': hashlib.sha256(stream.getvalue()).hexdigest(),
                        'sample_out_of_range_fraction': float(np.mean(np.abs(audio) > 1))})
    record = {'id': row['id'], 'source_id': row['source_id'], 'utc': now(), 'records': records,
              'spec_sha256': spec_sha, 'metric_source_sha256': sha(Path('src/sonic_panel/metrics.py'))}
    write_json(path, record)
    print(row['id'] + ': six local blends complete', flush=True)
    return record


def verify(out):
    folder = out / 'blend-a1'
    evidence = folder / 'download' / folder / 'result'
    spec = read_json(folder / 'spec.json')
    assert sha(evidence / 'spec.json') == sha(folder / 'spec.json')
    summary = read_json(evidence / 'summary.json')
    assert summary['spec_sha256'] == sha(folder / 'spec.json')
    assert summary['n_sources'] == 64 and len(summary['records']) == 384
    assert summary['packages'] == spec['packages'] and not summary['heldout_scored'] and not summary['inference_run']
    assert read_json(folder / 'accounting.json')['budget_charged']
    records = {(r['id'], r['alpha']): r for r in summary['records']}
    assert len(records) == 384
    errors = {m: 0.0 for m in ['mel_ssim', 'mr_stft', 'lsd', 'si_sdr']}
    errors_by_clip = []
    embeddings = {alpha: [] for alpha in spec['alphas']}
    files = {}
    for row in spec['rows']:
        local_path = out / 'local-blends' / (row['id'] + '.json')
        local = read_json(local_path)
        assert local['spec_sha256'] == sha(folder / 'spec.json')
        for expected in local['records']:
            alpha = expected['alpha']
            r = records[(row['id'], alpha)]
            role = 'alpha_' + str(alpha)
            receipt_path = evidence / role / (row['id'] + '.json')
            assert read_json(receipt_path) == r
            assert r['source_id'] == row['source_id']
            assert r['spec_sha256'] == sha(folder / 'spec.json')
            assert r['audio_npy_sha256'] == expected['audio_npy_sha256']
            assert r['sample_out_of_range_fraction'] == expected['sample_out_of_range_fraction']
            embedding_path = evidence / role / (row['id'] + '.npy')
            assert sha(embedding_path) == r['embedding_sha256']
            embedding = np.load(embedding_path, allow_pickle=False)
            assert embedding.shape == (512,) and np.isfinite(embedding).all()
            assert np.isfinite(r['metrics']['pq'])
            embeddings[alpha].append(embedding)
            clip_errors = {m: abs(expected['metrics'][m] - r['metrics'][m]) for m in errors}
            for metric, error in clip_errors.items():
                errors[metric] = max(errors[metric], error)
            if max(clip_errors.values()) > 1e-7:
                errors_by_clip.append({'id': row['id'], 'alpha': alpha, 'errors': clip_errors})
            if alpha == 0:
                original = read_json(B1 / 'metrics/input' / (row['id'] + '.json'))
                assert r['reused_copy_input'] and r['metrics'] == original['metrics']
                assert sha(embedding_path) == original['embedding_sha256']
            for path in [receipt_path, embedding_path]:
                files[str(path.relative_to(evidence))] = sha(path)
    status = 'verified' if not errors_by_clip else 'numerical_mismatch'
    write_json(out / 'blend-verification.json', {'utc': now(), 'status': status, 'n_sources': 64,
               'n_blends': 384, 'paired_values_recomputed': 1536, 'maximum_absolute_errors': errors,
               'mismatches': errors_by_clip, 'files': files, 'summary_sha256': sha(evidence / 'summary.json'),
               'spec_sha256': sha(folder / 'spec.json'),
               'learned_verification': 'Pinned offline model scoring; waveform/embedding/receipt hashes and aggregates audited.'})
    if errors_by_clip:
        raise ValueError('Investigate blend numerical differences without widening tolerance')
    targets = np.array([np.load(B1 / 'metrics/target' / (r['id'] + '.npy'), allow_pickle=False) for r in spec['rows']])
    curves = []
    arrays = {m: np.array([[records[(row['id'], a)]['metrics'][m] for a in spec['alphas']] for row in spec['rows']]) for m in PAIRED}
    for j, alpha in enumerate(spec['alphas']):
        metrics = {m: float(arrays[m][:, j].mean()) for m in PAIRED}
        metrics['fad_clap'] = frechet_distance(embeddings[alpha], targets)
        curves.append({'alpha': alpha, 'metrics': metrics, 'n_sources': 64,
                       'mean_sample_out_of_range_fraction': float(np.mean([records[(r['id'], alpha)]['sample_out_of_range_fraction'] for r in spec['rows']]))})
    oracle = {}
    for metric in PAIRED:
        chosen = np.argmax(DIRECTIONS[metric] * arrays[metric], axis=1)
        alpha_values = [spec['alphas'][j] for j in chosen]
        oracle[metric] = {'own_metric_mean': float(arrays[metric][np.arange(64), chosen].mean()),
                          'source_alphas': {r['source_id']: a for r, a in zip(spec['rows'], alpha_values)},
                          'alpha_counts': {str(a): alpha_values.count(a) for a in spec['alphas']}}
        if metric == 'mel_ssim':
            selected_metrics = {m: float(arrays[m][np.arange(64), chosen].mean()) for m in PAIRED}
            selected_embeddings = np.array([embeddings[a][i] for i, a in enumerate(alpha_values)])
            selected_metrics['fad_clap'] = frechet_distance(selected_embeddings, targets)
            oracle[metric]['all_metrics'] = selected_metrics
    best_fad = min(curves, key=lambda r: (r['metrics']['fad_clap'], r['alpha']))
    best_mel = min(curves, key=lambda r: (-r['metrics']['mel_ssim'], r['alpha']))
    write_json(out / 'blends.json', {'utc': now(), 'status': 'verified_validation_only', 'curves': curves,
               'oracle_by_metric': oracle, 'fad_best_global_alpha': best_fad,
               'validation_best_global_alpha_by_mel_ssim': best_mel,
               'oracle_scope': 'Per-source target-dependent upper bound on this finite validation blend grid. Not a deployable held-out rule.',
               'fad_scope': 'Global-alpha minimum among six fixed blends; full combinatorial FAD oracle not computed.',
               'verification_sha256': sha(out / 'blend-verification.json')})
    print({'status': 'verified', 'maximum_errors': errors, 'validation_global_alpha': best_mel['alpha']}, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--stage', choices=['local', 'verify'], required=True)
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    if args.stage == 'verify':
        verify(args.out)
    else:
        spec_path = args.out / 'blend-a1/spec.json'
        spec = read_json(spec_path)
        for name, expected in spec['b1_files'].items():
            assert sha(B1 / name) == expected
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            list(pool.map(local_job, [(row, args.out, sha(spec_path)) for row in spec['rows']]))
