"""Metadata-only resume binding; no audio/model execution on the host."""
from pathlib import PurePosixPath


def validate_resume_record(record, spec, seen):
    items = {item['row_id']: item for item in spec['items']}
    assert len(items) == len(spec['items']), 'Duplicate requested item'
    row_id = record['row_id']
    assert row_id in items and row_id not in seen, 'Unexpected or duplicate resumed item'
    for key, value in items[row_id].items():
        assert record.get(key) == value, 'Resume item identity mismatch: ' + key
    for key in ('contract_sha256', 'split_lock_sha256', 'engine', 'dataset_revision', 'source_hashes'):
        assert record.get(key) == spec[key], 'Resume pipeline mismatch: ' + key
    names = set()
    for file in record['files']:
        name = PurePosixPath(file['name'])
        assert not name.is_absolute() and len(name.parts) == 1 and name.name not in {'.', '..'}
        assert file['name'] not in names and file['bytes'] > 0
        assert len(file['sha256']) == 64 and set(file['sha256']) <= set('0123456789abcdef')
        names.add(file['name'])
    assert {'C.flac','X.flac','latents.npz','S.wav','S_FLOAT.wav','Cv_FLOAT.wav'} <= names
    assert record['latent_dtype'] == 'float32' and record['latent_shape'] == [2, 64, 645]
    assert record['sample_rate'] == 44100 and record['input_frames'] == 1323000
    assert record['score_support'] == [0, 1320960]
    assert record['starts'] == [0, 880640] and record['valid_samples'] == [1320960, 442360]
    assert record['author_export'] == 'PCM_16' and record['internal_export'] == 'FLOAT'
    return row_id
