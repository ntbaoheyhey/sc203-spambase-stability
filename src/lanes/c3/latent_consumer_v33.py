"""Kaggle-only file, PCM and tensor consumer; no models or quality metrics."""
import hashlib
import json
from pathlib import Path
import time


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def validate_record(record, item, spec):
    for key, value in item.items():
        assert record[key] == value, 'Canonical identity mismatch: ' + key
    assert record['split_lock_sha256'] == spec['split_lock_sha256']
    assert record['contract_sha256'] == spec['contract_sha256']
    assert record['dataset_revision'] == spec['dataset_revision']
    assert record['engine'] == 'SM5_PR5_FP32' and record['seed'] == 0
    assert record['latent_shape'] == [2, 64, 645] and record['latent_dtype'] == 'float32'
    assert record['starts'] == [0, 880640] and record['valid_samples'] == [1320960, 442360]
    assert record['input_frames'] == 1323000 and record['score_support'] == [0, 1320960]
    assert record['chunk_samples'] == 1320960 and record['overlap_samples'] == 440320
    assert record['author_export'] == 'PCM_16' and record['internal_export'] == 'FLOAT'
    files = {file['name']: file for file in record['files']}
    assert len(files) == len(record['files'])
    required = {'C.flac', 'X.flac', 'S.wav', 'S_FLOAT.wav', 'Cv_FLOAT.wav', 'latents.npz'}
    assert required <= set(files) <= required | {'S_author_reference.wav'}
    for arm in ['C', 'X']:
        assert files[arm + '.flac']['sha256'] == record[arm + '_flac_sha256']
    return files


def main(spec):
    inputs = Path('/') / 'kaggle/input'; assert inputs.is_dir(), 'Consumer executes on Kaggle only'
    import numpy as np
    import soundfile as sf
    started = time.monotonic()
    for path, digest in spec['source_hashes'].items():
        assert sha(path) == digest
    matches = [path for path in inputs.rglob(spec['input_result']['path']) if sha(path) == spec['input_result']['sha256']]
    assert len(matches) == 1
    source_path = matches[0]; source = json.loads(source_path.read_text())
    assert source['status'] == 'COMPLETE' and not source['failures'] and not source['remaining_ids']
    assert source['n_complete'] == source['n_requested'] == len(spec['items'])
    assert source['split_lock_sha256'] == spec['split_lock_sha256']
    assert source['contract_sha256'] == spec['contract_sha256']
    assert source['items'] == spec['record_pins']
    assert source['runtime']['tf32_matmul'] is True and source['runtime']['tf32_cudnn'] is True
    membership = {item['row_id']: item for item in spec['items']}
    out = Path('c3-v33-latent-consumer'); out.mkdir(exist_ok=False)
    receipts, failures = [], []
    for pin in spec['record_pins']:
        try:
            record_path = source_path.parent / 'items' / pin['row_id'] / 'record.json'
            assert sha(record_path) == pin['record_sha256']
            record = json.loads(record_path.read_text())
            files = validate_record(record, membership[pin['row_id']], spec)
            for name, file in files.items():
                path = record_path.parent / name
                assert path.stat().st_size == file['bytes'] and sha(path) == file['sha256']
            tensors = {}
            with np.load(record_path.parent / 'latents.npz', allow_pickle=False) as arrays:
                assert set(arrays.files) == {'z_hat', 'z_x'}
                for name in arrays.files:
                    value = arrays[name]
                    assert value.shape == (2, 64, 645) and value.dtype == np.float32 and np.isfinite(value).all()
                    tensors[name] = dict(shape=list(value.shape), dtype=str(value.dtype), finite=True,
                                         sha256_float32=hashlib.sha256(value.astype('<f4').tobytes()).hexdigest())
            arms = {}
            wavefiles = [('C', 'C.flac'), ('X', 'X.flac'), ('S', 'S.wav'),
                         ('S_FLOAT', 'S_FLOAT.wav'), ('Cv_FLOAT', 'Cv_FLOAT.wav')]
            if 'S_author_reference.wav' in files:
                wavefiles.append(('S_AUTHOR_REFERENCE', 'S_author_reference.wav'))
            for arm, filename in wavefiles:
                path = record_path.parent / filename
                wave, rate = sf.read(path, dtype='float32', always_2d=True)
                assert wave.shape == (1323000, 2) and rate == 44100 and np.isfinite(wave).all()
                pcm = hashlib.sha256(wave.astype('<f4').tobytes()).hexdigest()
                subtype = sf.info(path).subtype
                assert subtype == ('PCM_16' if arm in {'C', 'X', 'S', 'S_AUTHOR_REFERENCE'} else 'FLOAT')
                if arm in {'C', 'X'}:
                    assert pcm == record[arm + '_pcm_float32_sha256']
                arms[arm] = dict(path='c3-v33-latents/items/' + pin['row_id'] + '/' + filename,
                    sha256=files[filename]['sha256'], pcm_float32_sha256=pcm, frames=len(wave),
                    channels=2, sample_rate=rate, scoring_support=[0, 1320960], subtype=subtype)
            receipt = dict(row_id=pin['row_id'], source_id=pin['source_id'], record_sha256=pin['record_sha256'],
                           n_files_verified=len(files), arms=arms, tensors=tensors,
                           starts=record['starts'], valid_samples=record['valid_samples'], status='PASS')
            receipts.append(receipt)
            with (out / 'rows.jsonl').open('a') as stream:
                stream.write(json.dumps(receipt, allow_nan=False) + '\n')
        except Exception as error:
            failures.append(dict(row_id=pin['row_id'], error_type=type(error).__name__, message=str(error)))
        print(json.dumps(dict(event='LATENT_CONSUMER', checked=len(receipts), failed=len(failures))), flush=True)
    result = dict(status='PASS' if len(receipts) == len(spec['items']) and not failures else 'PARTIAL_CHECKPOINT',
                  receipts=receipts, failures=failures, n_items=len(receipts), n_requested=len(spec['items']),
                  input_result=spec['input_result'], split_lock_sha256=spec['split_lock_sha256'],
                  contract_sha256=spec['contract_sha256'], source_hashes=spec['source_hashes'],
                  canonical_offset=spec['canonical_offset'], consumer_account=spec['account'],
                  runtime=dict(numpy=np.__version__, soundfile=sf.__version__, libsndfile=sf.__libsndfile_version__),
                  model_calls=0, metric_calls=0, gpu_calls=0, waveform_changes=False,
                  scope='Mounted file/tensor/PCM integrity and geometry; no model regeneration or metric equivalence',
                  n_sources=len({row['source_id'] for row in receipts}), wall_s=time.monotonic() - started,
                  gate_eligible=False, local_audio_or_tensor_read=False)
    (out / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')

