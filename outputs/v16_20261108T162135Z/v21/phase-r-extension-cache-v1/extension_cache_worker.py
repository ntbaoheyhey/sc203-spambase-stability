"""Materialize registered extension rows from mounted verified train shards only."""
import collections
import hashlib
import io
import json
from pathlib import Path
import time

def write(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')

def validate_subset(manifest, spec):
    assert manifest['official_split'] == 'train'
    sources = spec['source_ids']
    assert sources and len(sources) == len(set(sources))
    assert set(sources) <= set(manifest['sources'])
    rows = [r for r in manifest['rows'] if r['source_id'] in sources]
    assert rows == spec['rows']
    assert len(rows) == len({r['id'] for r in rows}) == 7*len(sources)
    assert set(collections.Counter(r['source_id'] for r in rows).values()) == {7}
    assert all(r['official_split'] == 'train' and r['role'] == 'dev-extension' for r in rows)
    return rows

def resolve_shard(input_root, pin, owner, digest):
    candidates = []
    for result in Path(input_root).rglob('fgd-audio/result.json'):
        if digest(result) == owner['result']['sha256']:
            relative = Path(pin['stored_path'])
            assert not relative.is_absolute() and '..' not in relative.parts
            assert relative.parts[0] == 'fgd-audio'
            candidate = result.parent.parent/relative
            if candidate.is_file():
                candidates.append(candidate)
    assert len(candidates) == 1, 'Expected exactly one original cached shard mount'
    return candidates[0]

def main(spec):
    import numpy as np
    import pyarrow.parquet as pq
    import soundfile as sf
    from sonic_panel.fgd_contracts import pinned_json, sha256_file, verify_stored_shard, decoded_audio_digest, first_seen_receipt
    from fgd_prefetch_worker import check_row
    assert not Path('STOP').exists()
    for path, digest in spec['source_hashes'].items():
        assert sha256_file(path) == digest
    manifest = pinned_json(spec['manifest'])
    provenance = pinned_json(spec['cache_provenance'])
    assert manifest['dataset_revision'] == provenance['dataset_revision'] == spec['dataset_revision']
    rows = validate_subset(manifest, spec)
    owners = {owner['ref']:owner for owner in provenance['original_owners']}
    pins = {pin['shard']:pin for pin in provenance['files']}
    needed = sorted({row['shard'] for row in rows})
    assert set(needed) <= set(pins)
    assert {pins[name]['owner_ref'] for name in needed} == set(spec['source_refs'])
    out = Path('prepared-audio')
    out.mkdir(exist_ok=False)
    started = time.monotonic()
    write(out/'intent.json',dict(manifest_sha256=spec['manifest']['sha256'],source_ids=spec['source_ids'],
        cache_provenance_sha256=spec['cache_provenance']['sha256'],hf_downloads=0,metric_calls=0,model_calls=0))
    records, transfers = [], []
    try:
        for name in needed:
            assert not Path('STOP').exists()
            assert time.monotonic()-started < spec['worker_timeout_s']
            pin = pins[name]
            path = resolve_shard('/kaggle/input',pin,owners[pin['owner_ref']],sha256_file)
            verified = verify_stored_shard(path,dict(pin,whole_shard_download_allowed=True))
            verified.update(shard=name,owner_ref=pin['owner_ref'],owner_version=pin['owner_version'],
                mounted_relative_path=pin['stored_path'],hf_downloads=0)
            transfers.append(verified)
            table = pq.read_table(path,columns=['id','meta','input_sr','gt_sr','input_flac','gt_flac'],use_threads=False)
            assert len(table) == pin['stored_shard_official_rows']['train']
            for item in table.select(['meta']).to_pylist():
                meta = json.loads(item['meta']) if isinstance(item['meta'],str) else item['meta']
                assert meta['split'] == 'train'
            for row in [r for r in rows if r['shard'] == name]:
                item = table.slice(row['ordinal'],1).to_pylist()[0]
                check_row(item,row)
                folder = out/row['id']
                folder.mkdir(exist_ok=False)
                hashes = {}
                for column, branch in [('input_flac','X'),('gt_flac','C')]:
                    cell = item[column]
                    body = cell['bytes'] if isinstance(cell,dict) else cell
                    assert isinstance(body,bytes)
                    wave,rate = sf.read(io.BytesIO(body),dtype='float64',always_2d=True)
                    assert rate == 44100 and wave.shape == (1323000,2) and np.isfinite(wave).all()
                    decoded = decoded_audio_digest(wave,rate)
                    first = folder/('first-seen-'+branch+'.json')
                    first_pin = first_seen_receipt(first,dict(id=row['id'],source_id=row['source_id'],branch=branch,
                        official_split='train',role=row['role'],dataset_revision=spec['dataset_revision'],
                        metadata_row_sha256=row['metadata_row_sha256'],decoded=decoded,
                        original_flac_sha256=hashlib.sha256(body).hexdigest(),stored_shard_sha256=pin['expected_sha256']))
                    audio_path = folder/(branch+'.wav')
                    sf.write(audio_path,wave,rate,subtype='PCM_16')
                    hashes[branch] = dict(wav_sha256=sha256_file(audio_path),original_flac_sha256=hashlib.sha256(body).hexdigest(),
                        decoded=decoded,first_seen_sha256=first_pin)
                record = dict(id=row['id'],source_id=row['source_id'],role=row['role'],official_split='train',
                    revision=spec['dataset_revision'],hashes=hashes,metric_calls=0,
                    manifest_sha256=spec['manifest']['sha256'],stored_shard_sha256=pin['expected_sha256'])
                write(folder/'receipt.json',record)
                records.append(record)
            del table
            print(json.dumps(dict(complete_rows=len(records),expected=len(rows),shard=name)),flush=True)
        assert {r['id'] for r in records} == {r['id'] for r in rows}
        for source in spec['source_ids']:
            assert len({r['hashes']['C']['wav_sha256'] for r in records if r['source_id']==source}) == 1
        write(out/'result.json',dict(status='COMPLETE',rows=records,completed=len(records),expected=len(rows),
            sources=len(spec['source_ids']),source_ids=spec['source_ids'],transfers=transfers,
            manifest_sha256=spec['manifest']['sha256'],cache_provenance_sha256=spec['cache_provenance']['sha256'],
            metric_calls=0,model_calls=0,training=False,gpu_hours=0,hf_downloads=0,mac_audio_downloads=0,
            official_split='train',fresh_test_clean_accessed=False,wall_s=time.monotonic()-started))
    except BaseException as exc:
        write(out/'failure.json',dict(status='PARKED_DIAGNOSE',error_type=type(exc).__name__,
            completed=len(records),expected=len(rows),transfers=transfers,metric_calls=0,model_calls=0,
            hf_downloads=0,retry_without_reconciliation=False))
        raise RuntimeError('Extension cache materialization parked; inspect preserved receipt') from None
