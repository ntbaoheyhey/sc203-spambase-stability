"""Recompute every retrospective table/figure from preserved clip CSVs.

This does not rerun inference, and does not claim raw-audio end-to-end reproduction.
"""
import argparse
import csv
import hashlib
import json
import time
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import soundfile as sf
from msr_lab.research import audit_stems, holm, paired_summary

ROOT = Path(__file__).resolve().parents[1]


def write_csv(path, rows):
    if not rows:
        raise ValueError('No rows to write')
    with path.open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def reproduce(out):
    start = time.perf_counter()
    out.mkdir(parents=True, exist_ok=True)
    pairs, summaries, runtime, inputs = [], [], [], {}
    for split in ['validation', 'test']:
        path = ROOT / f'results/pilot_{split}/scores.csv'
        inputs[path.relative_to(ROOT).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
        with path.open(newline='') as stream:
            rows = list(csv.DictReader(stream))
        lookup = {(r['clip_id'], r['method']): r for r in rows}
        if len(lookup) != len(rows):
            raise ValueError('Duplicate scores')
        for row in rows:
            runtime.append({'split': split, 'clip_id': row['clip_id'], 'method': row['method'],
                'reported_pipeline_seconds': float(row['seconds']), 'rtf': float(row['rtf']),
                'interpretation': 'original stage timing; branches share work; not total wall time'})
        for condition in ['ALL'] + sorted({r['condition'] for r in rows}):
            for method, base in [('full', 'base'), ('pre', 'base'), ('post', 'base'), ('full', 'pre')]:
                chosen = [r for r in rows if r['method'] == method and r['active'] == 'True'
                          and (condition == 'ALL' or r['condition'] == condition)]
                delta = [float(r['si_sdr_db']) - float(lookup[r['clip_id'], base]['si_sdr_db']) for r in chosen]
                for seed in [203, 1203, 2203]:
                    summary = paired_summary(delta, [r['group_id'] for r in chosen], seed=seed)
                    summaries.append({'split': split, 'condition': condition, 'contrast': method + '-' + base,
                        'grouping': 'proxy_source_clip_or_encoded_target_hash_NOT_verified_song',
                        'inference_status': 'retrospective_exploratory_NOT_confirmatory', **summary})
                if condition != 'ALL':
                    for row, value in zip(chosen, delta):
                        pairs.append({'split': split, 'condition': condition, 'clip_id': row['clip_id'],
                            'group_id': row['group_id'], 'contrast': method + '-' + base,
                            'delta_si_sdr_db': value, 'source_csv': path.relative_to(ROOT).as_posix()})
    # One family of all retrospective contrasts, separately per Monte Carlo seed.
    for seed in [203, 1203, 2203]:
        family = [r for r in summaries if r['seed'] == seed]
        for row, p in zip(family, holm([r['wilcoxon_p'] for r in family])):
            row['holm_p'] = p
            row['interpretation'] = 'khong_phan_biet_duoc' if row['ci_contains_zero'] else 'proxy_only_no_song_inference'
    write_csv(out / 'paired_differences.csv', pairs)
    write_csv(out / 'statistics.csv', summaries)
    write_csv(out / 'runtime_original.csv', runtime)
    failures = [r for r in pairs if r['contrast'] == 'full-base' and r['delta_si_sdr_db'] < -3]
    write_csv(out / 'failures.csv', failures)
    for split in ['validation', 'test']:
        selected = [r for r in pairs if r['split'] == split and r['contrast'] == 'full-base']
        fig, ax = plt.subplots(figsize=(8, 4.8), layout='constrained')
        values = [r['delta_si_sdr_db'] for r in selected]
        ax.barh([r['clip_id'] for r in selected], values,
                color=['#a54732' if value < 0 else '#21665a' for value in values])
        ax.axvline(0, color='black', linewidth=.8)
        ax.axvline(.5, color='#555555', linestyle=':', label='Practical threshold +0.5 dB')
        ax.set_xlabel('Full minus base SI-SDR (dB)')
        ax.set_ylabel('Clip ID (not independent song ID)')
        ax.set_title(f'{split.capitalize()} pilot: retrospective paired changes')
        ax.legend(fontsize=8)
        fig.savefig(out / (split + '_paired.png'), dpi=150, metadata={'Software': 'SC203 MSR'})
        plt.close(fig)
    stems, rates = {}, {}
    for path in sorted((ROOT / 'demo/stems').glob('*.wav')):
        data, rate = sf.read(path, always_2d=True)
        stems[path.stem], rates[path.stem] = data.T, rate
        inputs[path.relative_to(ROOT).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    demo = audit_stems(stems, rates, len(sf.read(ROOT / 'demo/input.wav')[0]))
    write_csv(out / 'demo_stems.csv', demo['stems'])
    write_csv(out / 'demo_correlations.csv', demo['pairs'])
    (out / 'demo_audit.json').write_text(json.dumps(demo, indent=2) + '\n')
    # Failure spectra are measured from preserved waveforms by extract_failure_spectra.py.
    spectra_path = ROOT / 'results/v2/failure-audit/spectra.csv'
    if spectra_path.exists():
        inputs[spectra_path.relative_to(ROOT).as_posix()] = hashlib.sha256(spectra_path.read_bytes()).hexdigest()
        with spectra_path.open() as stream:
            spectra = list(csv.DictReader(stream))
        for clip in sorted({r['clip_id'] for r in spectra}):
            fig, ax = plt.subplots(figsize=(8, 4), layout='constrained')
            for method in ['target', 'base', 'full']:
                rr = [r for r in spectra if r['clip_id'] == clip and r['method'] == method]
                ax.plot([float(r['frequency_hz']) for r in rr], [float(r['psd_dbfs_per_hz']) for r in rr], label=method)
            ax.set(xlim=(20, 22050), ylim=(-160, -20), xscale='log',
                   xlabel='Frequency (Hz)', ylabel='Power spectral density (dBFS/Hz)', title=f'{clip}: measured Welch spectra')
            ax.legend()
            fig.savefig(out / (clip + '_spectrum.png'), dpi=150, metadata={'Software': 'SC203 MSR'})
            plt.close(fig)
    (out / 'provenance.json').write_text(json.dumps({'inputs_sha256': inputs,
        'command': 'python scripts/reproduce.py --out ' + out.as_posix(),
        'elapsed_seconds': time.perf_counter() - start,
        'model_inference_executed': False, 'group_ids_verified_as_songs': False}, indent=2) + '\n')
    print(f'Reproduced {len(summaries)} proxy summaries, {len(pairs)} pairs; {len(failures)} failures below -3 dB.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, default=Path('.qa/reproduced'))
    reproduce(parser.parse_args().out)
