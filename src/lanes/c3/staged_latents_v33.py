"""Transport-only adapter around the byte-pinned original SM5 latent worker."""
import hashlib
import json
from pathlib import Path
import shutil

SELF = 'src/lanes/c3/staged_latents_v33.py'


def validate_extension(spec):
    original = spec['parent_source_hashes']
    assert SELF not in original
    assert {k: v for k, v in spec['source_hashes'].items() if k != SELF} == original
    assert SELF in spec['source_hashes'], 'Transport adapter must be source-pinned'
    receipts = spec['resume_receipts']
    assert len({r['row_id'] for r in receipts}) == len(receipts)
    requested = {r['row_id'] for r in spec['items']}
    retained = {r['row_id'] for r in receipts}
    assert retained <= requested
    staged = spec['staged_inputs']['record_sha256']
    assert set(staged) == requested - retained, 'Stage must cover exactly the missing membership'


def original_resume_spec(spec, record_path):
    validate_extension(spec)
    raw = Path(record_path).read_bytes()
    record = json.loads(raw)
    pins = {r['row_id']: r['sha256'] for r in spec['resume_receipts']}
    assert hashlib.sha256(raw).hexdigest() == pins[record['row_id']]
    assert record['source_hashes'] == spec['parent_source_hashes']
    return dict(spec, source_hashes=spec['parent_source_hashes'])


def main(spec):
    assert (Path('/') / 'kaggle/input').is_dir(), 'Audio and inference stay on Kaggle'
    validate_extension(spec)
    from src.lanes.c3.latent import worker, resume
    from src.lanes.c3.latent.transport import validate_staged_record
    original_stage, original_copy = worker.stage, resume.copy_resume_files
    cache = {}

    def staged(item, current):
        import numpy as np
        import soundfile as sf
        pin = current['staged_inputs']
        if not cache:
            hits = [p for p in (Path('/') / 'kaggle/input').rglob('c3-v33-waveforms/result.json')
                    if worker.sha(p) == pin['result_sha256']]
            assert len(hits) == 1, 'Pinned CPU stage is missing or ambiguous'
            result = json.loads(hits[0].read_text())
            assert result['status'] == 'COMPLETE' and not result['failures']
            assert result['split_lock_sha256'] == current['split_lock_sha256']
            assert result['model_calls'] == result['metric_calls'] == 0
            assert {r['row_id'] for r in result['rows']} == set(pin['record_sha256'])
            cache.update(root=hits[0].parent, records={r['row_id']: r for r in result['rows']})
        source = cache['root'] / 'items' / item['row_id']
        raw = (source / 'record.json').read_bytes()
        assert hashlib.sha256(raw).hexdigest() == pin['record_sha256'][item['row_id']]
        record = json.loads(raw)
        assert record == cache['records'][item['row_id']]
        validate_staged_record(record, item, current['split_lock_sha256'])
        folder = worker.OUT / 'items' / item['row_id']; folder.mkdir(parents=True, exist_ok=False)
        waves, hashes = {}, {}
        for file in record['files']:
            path = source / file['name']; role = file['name'][0]
            assert path.stat().st_size == file['bytes'] and worker.sha(path) == file['sha256']
            wave, rate = sf.read(path, dtype='float32', always_2d=True)
            assert wave.shape == (1323000, 2) and rate == 44100 and np.isfinite(wave).all()
            digest = hashlib.sha256(wave.astype('<f4').tobytes()).hexdigest()
            assert digest == record[role + '_pcm_float32_sha256']
            shutil.copyfile(path, folder / file['name'])
            waves[role] = wave
            hashes[role + '_flac_sha256'] = file['sha256']
            hashes[role + '_pcm_float32_sha256'] = digest
        return folder, waves, hashes

    def copy_original(record_path, destination, current, seen):
        return original_copy(record_path, destination, original_resume_spec(current, record_path), seen)

    worker.stage = staged
    resume.copy_resume_files = copy_original
    try:
        worker.main(spec)
    finally:
        worker.stage = original_stage
        resume.copy_resume_files = original_copy
