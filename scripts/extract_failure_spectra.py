"""Read preserved pilot waveforms, never infer or alter them."""
import argparse
import csv
import hashlib
import json
import time
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import welch


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot-root', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    start = time.perf_counter()
    args.out.mkdir(parents=True, exist_ok=False)
    rows, sources = [], []
    for split in ['validation', 'test']:
        run = args.pilot_root / f'results/pilot_{split}'
        with (run / 'scores.csv').open() as stream:
            scores = list(csv.DictReader(stream))
        lookup = {(r['clip_id'], r['method']): r for r in scores}
        failures = [r for r in scores if r['method'] == 'full' and float(r['si_sdr_db']) - float(lookup[r['clip_id'], 'base']['si_sdr_db']) < -3]
        for row in failures:
            for method in ['target', 'base', 'full']:
                path = run / 'audio' / row['clip_id'] / (method + '.wav')
                data, sr = sf.read(path, always_2d=True)
                frequency, density = welch(data.T, fs=sr, nperseg=2048, noverlap=1536, scaling='density')
                power = 10 * np.log10(np.maximum(density.mean(axis=0), 1e-16))
                for hz, value in zip(frequency, power):
                    rows.append({'split': split, 'clip_id': row['clip_id'], 'method': method,
                                 'frequency_hz': float(hz), 'psd_dbfs_per_hz': float(value)})
                sources.append({'pilot_relative_path': path.relative_to(args.pilot_root).as_posix(),
                                'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'sample_rate': sr})
    with (args.out / 'spectra.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, list(rows[0])); writer.writeheader(); writer.writerows(rows)
    (args.out / 'provenance.json').write_text(json.dumps({'sources': sources,
        'elapsed_seconds': time.perf_counter() - start, 'new_inference': False,
        'command': 'python scripts/extract_failure_spectra.py --pilot-root <original-pilot> --out results/v2/failure-audit'}, indent=2) + '\n')
    print('Extracted', len(rows), 'spectral bins from', len(sources), 'preserved files')


if __name__ == '__main__':
    main()
