"""Matched CPU M/S control against the existing CPU L/R reconstruction."""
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
    out = Path('codec-ms-cpu'); out.mkdir(exist_ok=False)
    assert all(r['official_split'] == 'train' for r in spec['rows'])
    runtime = assets(spec)
    vae = AutoencoderOobleck.from_pretrained(str(runtime/'vae/vae'), local_files_only=True)
    vae = vae.to('cpu').eval().requires_grad_(False)
    prepared = {}
    for p in Path('/kaggle/input').rglob('prepared-audio/result.json'):
        result = json.loads(p.read_text()); assert result['status'] == 'COMPLETE'
        for row in result['rows']:
            if row['role'].startswith('dev-'):
                prepared[row['id']] = (p.parent/row['id']/'C.wav', row)
    chosen = {}
    for row in sorted(spec['rows'], key=lambda r:r['id']):
        chosen.setdefault(row['source_id'], row)
    records = []
    for source, row in sorted(chosen.items()):
        folder = out/source; folder.mkdir()
        path, receipt = prepared[row['id']]
        pin = receipt['hashes']['C']['wav_sha256']; assert sha(path) == pin
        wave, sr = sf.read(path, always_2d=True, dtype='float32')
        assert sr == 44100 and wave.shape == (1323000, 2)
        write(folder/'intent.json', dict(source_id=source, clean_sha256=pin,
            vae_mode='mode', device='cpu', precision='float32', metric_calls=0))
        ms = np.stack([(wave[:,0]+wave[:,1])/2, (wave[:,0]-wave[:,1])/2], axis=1)
        tick = time.monotonic()
        with torch.inference_mode():
            z = vae.encode(torch.from_numpy(ms.T.copy())[None]).latent_dist.mode()
            decoded = vae.decode(z).sample[0].T.numpy()
        lr = np.stack([decoded[:,0]+decoded[:,1], decoded[:,0]-decoded[:,1]], axis=1)
        assert lr.shape == (1320960, 2) and np.isfinite(lr).all()
        sf.write(folder/'Cv-MS.wav', np.clip(lr,-1,1),44100,subtype='PCM_16')
        record = dict(source_id=source, clean_sha256=pin, sha256=sha(folder/'Cv-MS.wav'),
            seconds=time.monotonic()-tick, device='cpu', official_split='train', metric_calls=0)
        write(folder/'receipt.json', record); records.append(record)
        print(json.dumps(dict(completed=len(records),expected=len(chosen))),flush=True)
    write(out/'result.json',dict(status='COMPLETE',sources=len(chosen),rows=records,
        wall_s=time.monotonic()-start,metric_calls=0,official_split='train',device='cpu'))
