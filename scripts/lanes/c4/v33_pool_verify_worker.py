"""Verify the complete, pinned POOL_TRAIN shard on the C4 Kaggle account."""
import hashlib
import json
from pathlib import Path
import time


def sha(path):
    value = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1048576), b''):
            value.update(chunk)
    return value.hexdigest()


def main(spec):
    assert (Path('/')/'kaggle/input').is_dir()
    import numpy as np
    import soundfile as sf
    started = time.perf_counter()
    for name, expected in spec['source_hashes'].items():
        assert sha(name) == expected
    binding = spec['binding']
    count = binding['require_sources']
    assert count in (8, 64)
    matches = [p for p in (Path('/')/'kaggle/input').rglob('c3-v33-waveforms/result.json')
               if sha(p) == binding['result_sha256']]
    assert len(matches) == 1, 'Unique pinned C3 POOL_TRAIN receipt is required'
    source = matches[0]
    data = json.loads(source.read_text())
    assert data['status'] == 'COMPLETE' and not data['failures']
    assert data['n_complete'] == data['n_requested'] == len(data['rows']) == count
    assert data['split_lock_sha256'] == binding['split_lock_sha256']
    assert [row['source_id'] for row in data['rows']] == binding['source_ids']
    assert len(set(binding['source_ids'])) == count
    records = []
    for row in data['rows']:
        assert row['split'] == 'POOL_TRAIN' and row['inner_split'] == 'train'
        assert row['split_lock_sha256'] == binding['split_lock_sha256']
        assert Path(row['row_id']).name == row['row_id'] and row['row_id'] not in ('', '.', '..')
        assert row['score_support'] == [0, 1320960] and row['frames'] == 1323000
        files = {item['name']: item for item in row['files']}
        assert set(files) == {'C.flac', 'X.flac'} and len(row['files']) == 2
        for arm in ('C', 'X'):
            path = source.parent/'items'/row['row_id']/(arm+'.flac')
            path.resolve().relative_to(source.parent.resolve())
            item = files[arm+'.flac']
            assert path.stat().st_size == item['bytes']
            digest = sha(path)
            assert digest == item['sha256'] == row[arm+'_flac_sha256']
            value, sr = sf.read(path, dtype='float32', always_2d=True)
            assert value.shape == (1323000, 2) and sr == 44100 and np.isfinite(value).all()
            pcm_digest = hashlib.sha256(value.tobytes()).hexdigest()
            assert pcm_digest == row[arm+'_pcm_float32_sha256']
            records.append(dict(source_id=row['source_id'], row_id=row['row_id'], arm=arm,
                sha256=digest, pcm_float32_sha256=pcm_digest, bytes=item['bytes'],
                frames=len(value), sample_rate=sr, channels=2, subtype=sf.info(path).subtype))
    out = Path('c4-v33-pool-verify'); out.mkdir(exist_ok=False)
    result = dict(status='COMPLETE_C4_V33_POOL_VERIFY', all_pass=len(records) == 2*count,
        source_hashes=spec['source_hashes'], binding=binding, rows=records,
        n_sources=count, verified_audio_files=len(records), real_audio_reads=len(records),
        model_calls=0, metric_calls=0, training_steps=0, gpu_h=0,
        wall_s=time.perf_counter()-started,
        scope='C4 private mount and byte/PCM/geometry integrity only; no training or quality scores')
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
