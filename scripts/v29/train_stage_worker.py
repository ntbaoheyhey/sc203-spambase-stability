"""Kaggle-only v29 TRAIN inputs/public assets. No model loading or metrics."""
import hashlib
import json
from pathlib import Path
import shutil
import time
from urllib.parse import urlencode, urlparse
import urllib.request
from urllib.error import HTTPError, URLError


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def retry(fn, out, label):
    for attempt in range(1, 4):
        try:
            return fn(attempt)
        except (URLError, TimeoutError, ConnectionError) as error:
            status = getattr(error, 'code', None)
            with (out / 'network-events.jsonl').open('a') as stream:
                stream.write(json.dumps(dict(label=label, attempt=attempt,
                    error_type=type(error).__name__, status=status)) + '\n')
            if attempt == 3 or isinstance(error, HTTPError) and status not in [408, 429, 500, 502, 503, 504]:
                raise
            time.sleep(5 * attempt)


def main(spec):
    assert Path('/kaggle/input').exists(), 'All waveform/model files stay on Kaggle'
    import numpy as np
    import soundfile as sf
    start = time.perf_counter()
    out = Path('v29-train-stage'); out.mkdir(exist_ok=False)
    cohort = spec['cohort']
    assert cohort['status'] == 'LOCKED_V29_TRAIN_SELECTION24'
    assert len(cohort['rows']) == len(set(cohort['source_ids'])) == 24
    assert [r['source_id'] for r in cohort['rows']] == cohort['source_ids']
    assert all(r['official_split'] == 'train' for r in cohort['rows'])
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    matches = [p for p in Path('/kaggle/input').rglob('train-stage/result.json')
               if sha(p) == spec['clean_stage_sha256']]
    assert len(matches) == 1, 'Same-owner clean TRAIN mount required'
    clean_root = matches[0].parent
    prior = json.loads(matches[0].read_text())
    assert prior['dataset_revision'] == cohort['dataset_revision']
    used = 0

    def download(url, dest, limit, label):
        nonlocal used
        assert urlparse(url).scheme == 'https'
        assert urlparse(url).netloc in ['datasets-server.huggingface.co', 'huggingface.co',
                                       'github.com', 'files.pythonhosted.org']
        def action(attempt):
            nonlocal used
            part = dest.with_name(dest.name + f'.part{attempt}')
            current = 0
            with urllib.request.urlopen(url, timeout=60) as response, part.open('wb') as stream:
                for block in iter(lambda: response.read(131072), b''):
                    current += len(block); used += len(block)
                    assert current <= limit and used <= spec['max_transfer_bytes']
                    stream.write(block)
            shutil.copyfile(part, dest)
            return dest
        return retry(action, out, label)

    rows = []
    for item in cohort['rows']:
        sid = item['source_id']
        clean = clean_root / item['C_file']
        assert sha(clean) == item['C_sha256']
        info = sf.info(clean)
        assert (info.frames, info.samplerate, info.channels) == (1323000, 44100, 2)
        query = urlencode(dict(dataset='amaai-lab/SonicMasterDataset', config='default', split='train',
                               offset=item['global_index'], length=1))
        def metadata(_attempt):
            with urllib.request.urlopen('https://datasets-server.huggingface.co/rows?' + query, timeout=45) as response:
                return json.load(response)
        wrapped = retry(metadata, out, item['id'])['rows'][0]
        raw = wrapped['row']; meta = json.loads(raw['meta']) if isinstance(raw['meta'], str) else raw['meta']
        assert wrapped['row_idx'] == item['global_index'] and str(raw['id']) == item['id']
        assert str(meta['source_id']) == sid and meta['split'] == 'train'
        assert all(meta[k] == item[k] for k in ['prompt', 'alt_prompt', 'clip_start', 'clip_end'])
        url = raw['input_flac'][0]['src']; parsed = urlparse(url)
        prefix = '/cached-assets/amaai-lab/SonicMasterDataset/--/' + cohort['dataset_revision']
        prefix += '/--/default/train/' + str(item['global_index']) + '/input_flac/'
        assert parsed.netloc == 'datasets-server.huggingface.co' and parsed.path.startswith(prefix)
        folder = out / 'audio' / item['id']; folder.mkdir(parents=True)
        flac = download(url, folder / 'X.flac', 20_000_000, item['id'])
        wave, rate = sf.read(flac, dtype='float32', always_2d=True)
        assert rate == 44100 and wave.shape == (1323000, 2) and np.isfinite(wave).all()
        sf.write(folder / 'X.wav', wave, rate, subtype='FLOAT')
        shutil.copyfile(clean, folder / 'C.wav')
        assert sha(folder / 'C.wav') == item['C_sha256']
        row = dict(item, C_file=str((folder / 'C.wav').relative_to(out)),
                   X_file=str((folder / 'X.wav').relative_to(out)), X_sha256=sha(folder / 'X.wav'),
                   X_flac_sha256=sha(flac), frames=1323000, sample_rate=44100)
        rows.append(row)
        with (out / 'per_item.jsonl').open('a') as stream:
            stream.write(json.dumps(row) + '\n')
        print('V29_TRAIN_STAGED', sid, len(rows), flush=True)

    assets = []; asset_root = out / 'assets'; asset_root.mkdir()
    for pin in spec['assets']:
        dest = asset_root / pin['filename']
        download(pin['url'], dest, pin['bytes'], pin['filename'])
        assert dest.stat().st_size == pin['bytes']
        digest = sha(dest)
        if pin['sha256'] is not None:
            assert digest == pin['sha256']
        assets.append(dict(pin, sha256=digest, path=str(dest.relative_to(out)),
            upstream_sha256_available=pin['sha256'] is not None))
        dump(out / 'assets.json', assets)
        print('V29_ASSET_STAGED', pin['filename'], pin['bytes'], flush=True)
    result = dict(status='COMPLETE_V29_TRAIN_STAGING', cohort_sha256=spec['cohort_sha256'],
        source_ids=cohort['source_ids'], n_sources=24, rows=rows, assets=assets,
        official_split='train', same_owner_mount=True, new_test_accessed=False,
        model_calls=0, metric_calls=0, transferred_bytes=used, wall_s=time.perf_counter()-start)
    dump(out / 'result.json', result)


if __name__ == '__main__':
    raise RuntimeError('Use committed package spec')
