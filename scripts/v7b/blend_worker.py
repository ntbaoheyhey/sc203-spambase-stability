"""Score the preregistered validation blend grid; never invoke SonicMaster."""

import argparse
import hashlib
import importlib.metadata
import io
from pathlib import Path
import time

import numpy as np
import torch

from sonic_panel.b0 import SAMPLES
from sonic_panel.b1 import metric_models, pq_score
from sonic_panel.metrics import clap_embedding, paired_metrics
from sonic_refine.common import now, read_json, sha, write_json
from sonic_refine.data import load_audio


def array_hash(audio):
    stream = io.BytesIO()
    np.save(stream, audio, allow_pickle=False)
    return hashlib.sha256(stream.getvalue()).hexdigest()


def main(args):
    out, b1 = args.out, args.b1
    spec = read_json(args.spec)
    for name, expected in spec['b1_files'].items():
        if sha(b1 / name) != expected:
            raise ValueError('Verified B1 input changed: ' + name)
    torch.set_num_threads(2)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    clap, pq, error = metric_models(args.assets)
    if pq is None:
        raise RuntimeError(f'Locked PQ unavailable: {error}')
    packages = {name: importlib.metadata.version(name) for name in spec['packages']}
    if packages != spec['packages']:
        raise ValueError('Metric package versions differ from B1')
    started = time.monotonic()
    records = []
    for row in spec['rows']:
        source = load_audio(b1 / 'audio' / row['id'] / 'input.flac')[:, :SAMPLES]
        target = load_audio(b1 / 'audio' / row['id'] / 'target.flac')[:, :SAMPLES]
        baseline = np.load(b1 / 'baseline' / row['id'] / 'audio.npy', allow_pickle=False)
        for alpha in spec['alphas']:
            if time.monotonic() - started > args.max_seconds:
                raise TimeoutError('Preserve completed blend receipts at soft stop')
            audio = source + np.float32(alpha) * (baseline - source)
            assert audio.dtype == np.float32 and audio.shape == target.shape
            role = 'alpha_' + str(alpha)
            folder = out / role
            folder.mkdir(parents=True, exist_ok=True)
            audio_hash = array_hash(audio)
            reused = alpha == 0 and np.array_equal(audio, source)
            if reused:
                receipt = read_json(b1 / 'metrics/input' / (row['id'] + '.json'))
                metrics = receipt['metrics']
                embedding = np.load(b1 / 'metrics/input' / (row['id'] + '.npy'), allow_pickle=False)
            else:
                metrics = paired_metrics(audio, target)
                with torch.inference_mode():
                    embedding = clap_embedding(clap, audio)
                    metrics['pq'] = pq_score(pq, audio)
            np.save(folder / (row['id'] + '.npy'), embedding, allow_pickle=False)
            record = {'id': row['id'], 'source_id': row['source_id'], 'alpha': alpha,
                      'metrics': metrics, 'audio_npy_sha256': audio_hash,
                      'embedding_sha256': sha(folder / (row['id'] + '.npy')),
                      'reused_copy_input': reused,
                      'sample_out_of_range_fraction': float(np.mean(np.abs(audio) > 1)),
                      'spec_sha256': sha(args.spec), 'utc': now()}
            write_json(folder / (row['id'] + '.json'), record)
            records.append(record)
        write_json(out / 'progress.json', {'completed': len(records), 'expected': 384, 'utc': now()})
        print(f'Blend metrics: {len(records)}/384', flush=True)
    write_json(out / 'summary.json', {'status': 'complete_pending_verification', 'records': records,
               'spec_sha256': sha(args.spec), 'n_sources': 64, 'alphas': spec['alphas'],
               'packages': packages, 'wall_seconds': time.monotonic() - started,
               'inference_run': False, 'heldout_scored': False})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['out', 'b1', 'assets', 'spec']:
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--max-seconds', type=int, default=3000)
    main(parser.parse_args())
