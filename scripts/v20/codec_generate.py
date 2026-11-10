"""Descriptive CPU clean roundtrips, once per unique source, no scoring."""
import json
from pathlib import Path
import time
import numpy as np
import soundfile as sf
import torch
from diffusers import AutoencoderOobleck
from generation_worker import assets, sha, write


def main(spec):
    start = time.monotonic()
    out = Path('codec-generated'); out.mkdir(exist_ok=False)
    runtime = assets(spec)
    vae = AutoencoderOobleck.from_pretrained(str(runtime/'vae/vae'), local_files_only=True)
    vae = vae.to('cpu').eval().requires_grad_(False)
    files = {}
    for p in Path('/kaggle/input').rglob('*.wav'):
        files.setdefault(p.name, []).append(p)
    prepared = {}
    for p in Path('/kaggle/input').rglob('prepared-audio/result.json'):
        summary = json.loads(p.read_text())
        assert summary['status'] == 'COMPLETE'
        for row in summary['rows']:
            if row['role'].startswith('dev-'):
                prepared[row['id']] = (p.parent/row['id']/'C.wav', row['hashes']['C']['wav_sha256'])
    records = []
    assert len({r['source_id'] for r in spec['rows']}) == len(spec['rows'])
    for row in spec['rows']:
        folder = out/row['source_id']; folder.mkdir()
        if row['official_split'] == 'test':
            candidates = files[row['sample_id']+'_clean.wav']
            path = next(p for p in candidates if sha(p) == row['clean_sha256'])
            pin = row['clean_sha256']
        else:
            assert row['official_split'] == 'train'
            path, pin = prepared[row['sample_id']]
        assert sha(path) == pin
        wave, sr = sf.read(path, always_2d=True, dtype='float32')
        assert sr == 44100 and wave.shape == (1323000, 2)
        write(folder/'intent.json', dict(source_id=row['source_id'], input_sha256=pin,
            vae_mode='mode', precision='float32', device='cpu', selection=False))
        tick = time.monotonic()
        with torch.inference_mode():
            latent = vae.encode(torch.from_numpy(wave.T.copy())[None]).latent_dist.mode()
            cv = vae.decode(latent).sample[0].T.numpy()
        assert cv.shape == (1320960, 2) and np.isfinite(cv).all()
        sf.write(folder/'Cv.wav', np.clip(cv, -1, 1), 44100, subtype='PCM_16')
        record = dict(source_id=row['source_id'], sample_id=row['sample_id'],
            official_split=row['official_split'], input_sha256=pin,
            sha256=sha(folder/'Cv.wav'), seconds=time.monotonic()-tick, metric_calls=0)
        write(folder/'receipt.json', record); records.append(record)
        print(json.dumps(dict(completed=len(records), total=len(spec['rows']))), flush=True)
    write(out/'result.json', dict(status='COMPLETE', rows=records, completed=len(records),
        wall_s=time.monotonic()-start, device='cpu', metric_calls=0, selection=False))
