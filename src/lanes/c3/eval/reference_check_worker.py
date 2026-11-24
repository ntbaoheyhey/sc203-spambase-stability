"""Kaggle-only release consumer and numerical full/prefix transport controls."""
import hashlib
import json
from pathlib import Path
import time
from .devfit_score_worker import mounted, sha
from .manifest_v33 import validate_audio_geometry, validate_identity


def main(spec):
    assert (Path('/') / 'kaggle/input').is_dir()
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    from .scorer_v33 import configure_runtime, Scorer
    from src.lanes.c3.latent.transport import validate_staged_record
    pins = configure_runtime(spec['account'])
    import numpy as np
    import soundfile as sf
    started = time.monotonic()
    engine = Scorer(pins, profile='fast')
    membership = {item['row_id']: item for item in spec['membership']}
    receipts, controls = [], []
    seen_sources = set()
    for item in spec['items']:
        validate_identity(item, membership)
        stage_path = mounted(item['reference_record'])
        stage = json.loads(stage_path.read_text())
        validate_staged_record(stage, membership[item['row_id']], spec['split_lock_sha256'])
        latent_path = mounted(item['latent_record'])
        record = json.loads(latent_path.read_text())
        assert record['split_lock_sha256'] == spec['split_lock_sha256']
        assert record['contract_sha256'] == spec['contract_sha256']
        for key, value in membership[item['row_id']].items():
            assert record[key] == value
        for file in record['files']:
            path = latent_path.parent / file['name']
            assert path.stat().st_size == file['bytes'] and sha(path) == file['sha256']
        with np.load(latent_path.parent / 'latents.npz', allow_pickle=False) as arrays:
            assert set(arrays.files) == {'z_hat', 'z_x'}
            for value in arrays.values():
                assert value.shape == (2, 64, 645) and value.dtype == np.float32 and np.isfinite(value).all()
        files = {file['name']: file for file in record['files']}
        waves, audio_pins = {}, {}
        for arm, filename in [('C', 'C.flac'), ('X', 'X.flac'), ('S', 'S.wav'), ('Cv_FLOAT', 'Cv_FLOAT.wav')]:
            path = latent_path.parent / filename
            wave, rate = sf.read(path, dtype='float32', always_2d=True)
            assert np.isfinite(wave).all()
            pcm_hash = hashlib.sha256(wave.astype('<f4').tobytes()).hexdigest()
            pin = dict(path='c3-v33-latents/items/' + item['row_id'] + '/' + filename,
                       sha256=files[filename]['sha256'], pcm_float32_sha256=pcm_hash,
                       frames=len(wave), scoring_support=[0, 1320960], subtype=sf.info(path).subtype)
            validate_audio_geometry(arm, pin, frames=len(wave), channels=wave.shape[1], sample_rate=rate)
            if arm in {'C', 'X'}:
                assert pin['sha256'] == stage[arm + '_flac_sha256']
                assert pcm_hash == stage[arm + '_pcm_float32_sha256'] == record[arm + '_pcm_float32_sha256']
            if arm == 'S':
                assert pin['subtype'] == 'PCM_16'
            if arm == 'Cv_FLOAT':
                assert pin['subtype'] == 'FLOAT'
            waves[arm], audio_pins[arm] = wave, pin
        receipts.append(dict(row_id=item['row_id'], source_id=item['source_id'],
                             latent_record=item['latent_record'], reference_record=item['reference_record'],
                             arms=audio_pins, n_files_verified=len(record['files']),
                             tensor_shape=[2, 64, 645], tensor_dtype='float32'))
        if item['source_id'] not in seen_sources:
            seen_sources.add(item['source_id'])
            for arm in ['S', 'Cv_FLOAT']:
                prefix = waves[arm][:1320960].copy()
                validate_audio_geometry(arm + '_PREFIX_CONTROL', dict(frames=1320960,
                    scoring_support=[0,1320960]), frames=len(prefix), channels=2, sample_rate=44100)
                full = engine.score(waves['C'], waves['X'], waves[arm], item=item)
                cropped = engine.score(waves['C'], waves['X'], prefix, item=item)
                controls.append(dict(row_id=item['row_id'], arm=arm,
                    full_frames=1323000, prefix_frames=1320960, exact_all_score_fields=full == cropped,
                    full=full, prefix=cropped))
        print(json.dumps(dict(event='REFERENCE_CONSUMER_VERIFIED', row_id=item['row_id'],
                              n_items=len(receipts), n_prefix_controls=len(controls))), flush=True)
    out = Path('c3-v33-reference-check')
    out.mkdir(exist_ok=True)
    result = dict(status='PASS' if all(row['exact_all_score_fields'] for row in controls) else 'DIAGNOSTIC_DRIFT',
        receipts=receipts, controls=controls, n_items=len(receipts),
        n_sources=len(seen_sources), n_prefix_controls=len(controls),
        split_lock_sha256=spec['split_lock_sha256'], contract_sha256=spec['contract_sha256'],
        source_hashes=spec['source_hashes'], wall_s=time.monotonic()-started,
        scope='Same-owner consumer file/tensor/PCM checks and fast prefix equivalence; no learned metrics or gate',
        gate_eligible=False)
    (out / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
