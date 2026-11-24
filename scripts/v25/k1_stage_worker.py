"""Stage only the preregistered K1 inputs, on Kaggle CPU."""
import json
from pathlib import Path
import shutil
import time
from urllib.parse import urlencode, urlparse
import urllib.request
from train_stage_worker import retrieve, sha


def main(spec):
    assert Path('/kaggle/input').exists()
    import numpy as np
    import soundfile as sf
    started = time.perf_counter()
    out = Path(spec.get('output_root','k1-stage')); out.mkdir()
    matches = [p for p in Path('/kaggle/input').rglob('train-stage/result.json')
               if sha(p) == spec['cohort']['clean_stage_sha256']]
    assert len(matches) == 1
    clean_root = matches[0].parent
    dataset = 'amaai-lab/SonicMasterDataset'
    revision = spec['cohort']['dataset_revision']
    rows = []; transferred = 0
    for item in spec['cohort']['rows']:
        assert item['official_split'] == 'train'
        c = clean_root/item['C_file']; assert sha(c) == item['C_sha256']
        query = urlencode(dict(dataset=dataset, config='default', split='train',
                               offset=item['global_index'], length=1))
        def metadata(_attempt):
            with urllib.request.urlopen('https://datasets-server.huggingface.co/rows?'+query, timeout=60) as r:
                return json.load(r)
        data = retrieve(metadata, out, item['id'], 'metadata')
        wrapped = data['rows'][0]; raw = wrapped['row']; meta = raw['meta']
        meta = json.loads(meta) if isinstance(meta, str) else meta
        assert wrapped['row_idx'] == item['global_index'] and str(raw['id']) == item['id']
        assert str(meta['source_id']) == item['source_id'] and meta['split'] == 'train'
        assert all(meta[k] == item[k] for k in ['prompt', 'alt_prompt', 'clip_start', 'clip_end'])
        url = raw['input_flac'][0]['src']; parts = urlparse(url)
        prefix = f'/cached-assets/{dataset}/--/{revision}/--/default/train/{item["global_index"]}/input_flac/'
        assert parts.scheme == 'https' and parts.netloc == 'datasets-server.huggingface.co' and parts.path.startswith(prefix)
        folder = out/'audio'/item['id']; folder.mkdir(parents=True)
        def download(attempt):
            nonlocal transferred
            dest = folder/f'X-download-{attempt}.flac'
            with urllib.request.urlopen(url, timeout=120) as r, dest.open('wb') as f:
                for block in iter(lambda: r.read(131072), b''):
                    transferred += len(block)
                    assert transferred <= 1_000_000_000
                    f.write(block)
            return dest
        flac = retrieve(download, out, item['id'], 'input_audio')
        info = sf.info(flac)
        assert (info.frames, info.samplerate, info.channels) == (1323000, 44100, 2)
        wave, sr = sf.read(flac, dtype='float32', always_2d=True)
        assert np.isfinite(wave).all()
        sf.write(folder/'X.wav', wave, sr, subtype='FLOAT')
        shutil.copyfile(c, folder/'C.wav')
        row = dict(item, X_file=str((folder/'X.wav').relative_to(out)),
                   X_sha256=sha(folder/'X.wav'), X_flac_sha256=sha(flac),
                   C_file=str((folder/'C.wav').relative_to(out)))
        rows.append(row)
        with (out/'per_item.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')
        print('TRAIN_INPUT_STAGED', item['id'], len(rows), flush=True)
    result = dict(status=spec.get('result_status','COMPLETE_K1_TRAIN_STAGING'), rows=rows, n_items=len(rows),
        cohort_sha256=spec['cohort_sha256'], wall_s=time.perf_counter()-started, gpu_h=0,
        transferred_bytes=transferred, metric_calls=0, model_calls=0)
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
