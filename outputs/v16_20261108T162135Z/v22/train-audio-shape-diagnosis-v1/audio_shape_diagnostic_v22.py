"""Read original stored train FLAC headers and hashes; no extraction recovery."""
import hashlib
import io
import json
from pathlib import Path


def main(spec):
    import numpy as np
    import pyarrow.parquet as pq
    import soundfile as sf
    from sonic_panel.fgd_contracts import decoded_audio_digest, sha256_file, verify_stored_shard
    from sonic_panel.fgd_train_audio import check_metadata

    out = Path('audio-shape-diagnostic')
    out.mkdir(exist_ok=False)
    runtime = json.loads(Path('offline-bootstrap/result.json').read_text())
    assert runtime['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
    assert runtime['target_account'] == spec['account']
    for name, digest in spec['source_hashes'].items():
        assert sha256_file(name) == digest
    assert not Path('STOP').exists()
    matches = [p for p in Path('/kaggle/input').rglob('train-audio/failure.json')
               if sha256_file(p) == spec['failure']['sha256']]
    assert len(matches) == 1, 'Original failed owner must be uniquely mounted'
    root = matches[0].parent.parent
    rows = []
    checked = {}
    for row in spec['rows']:
        assert not Path('STOP').exists()
        pin = spec['shards'][row['shard']]
        if row['shard'] not in checked:
            paths = list((root / 'train-audio-owner/verified-shards').glob(Path(row['shard']).stem + '-attempt-*.parquet'))
            valid = [p for p in paths if p.stat().st_size == pin['size'] and sha256_file(p) == pin['expected_sha256']]
            assert len(valid) == 1, 'Original verified shard required; no download fallback'
            verify_stored_shard(valid[0], pin)
            checked[row['shard']] = valid[0]
        table = pq.read_table(checked[row['shard']], columns=['id', 'meta', 'input_sr', 'gt_sr', 'input_flac', 'gt_flac'], use_threads=False)
        item = table.slice(row['ordinal'], 1).to_pylist()[0]
        check_metadata(item, row)
        result = dict(id=row['id'], source_id=row['source_id'], shard=row['shard'], ordinal=row['ordinal'], official_split='train')
        for column, branch in [('input_flac', 'X'), ('gt_flac', 'C')]:
            cell = item[column]
            body = cell['bytes'] if isinstance(cell, dict) else cell
            assert isinstance(body, bytes)
            info = sf.info(io.BytesIO(body))
            wave, rate = sf.read(io.BytesIO(body), dtype='float32', always_2d=True)
            observed = dict(frames=info.frames, channels=info.channels, sample_rate=info.samplerate,
                            format=info.format, subtype=info.subtype, original_flac_sha256=hashlib.sha256(body).hexdigest(),
                            decoded=decoded_audio_digest(wave, rate), finite=bool(np.isfinite(wave).all()))
            prior = spec.get('first_seen', {}).get(row['id'], {}).get(branch)
            if prior is not None:
                assert prior['decoded'] == observed['decoded']
                assert prior['original_flac_sha256'] == observed['original_flac_sha256']
            result[branch] = observed
        rows.append(result)
        print(json.dumps(dict(id=row['id'], X_shape=[result['X']['frames'], result['X']['channels']], C_shape=[result['C']['frames'], result['C']['channels']])), flush=True)
        del table, item, body, wave
    result = dict(status='ORIGINAL_TRAIN_AUDIO_SHAPES_DIAGNOSED', original_failure=spec['failure'], rows=rows,
                  runtime=runtime['runtime'], source_hashes=spec['source_hashes'], new_downloads=0,
                  audio_mutations=0, metric_calls=0, model_calls=0, training_steps=0,
                  interpretation='Headers and original decoded hashes only. No shape/crop repair or scientific use is authorized by this diagnostic.')
    (out / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
