"""Audit metadata for independently expected audio digests; read no audio."""
import collections
import datetime
import hashlib
import json
from pathlib import Path
import re


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists()
    meta = Path('../sonicmaster-kaggle/.qa/sonic-metadata')
    receipt_path = meta/'receipt.json'
    receipt = json.loads(receipt_path.read_text())
    original_audit_path = Path(Path('docs/v16/OUTPUT').read_text().strip())/'v20b/data/audit.json'
    original = json.loads(original_audit_path.read_text())
    assert sha(receipt_path) == original['metadata_receipt_sha256']
    assert receipt['revision'] == original['dataset_revision']
    schemas, splits, sources = collections.Counter(), collections.Counter(), collections.defaultdict(set)
    hash_keys, hex_values, files = [], [], []
    rows = 0

    def inspect(value, path, row_id, file):
        if isinstance(value, dict):
            for key, child in value.items():
                address = path+'.'+key
                schemas[address] += 1
                if re.search(r'sha|hash|checksum|digest|md5', key, re.I):
                    hash_keys.append(dict(file=file, row_id=row_id, field=address))
                inspect(child, address, row_id, file)
        elif isinstance(value, list):
            for child in value:
                inspect(child, path+'[]', row_id, file)
        elif isinstance(value, str):
            if re.fullmatch(r'[0-9a-fA-F]{64}', value):
                hex_values.append(dict(file=file, row_id=row_id, field=path))

    for pin in receipt['files']:
        p = meta/pin['path']
        actual = sha(p)
        assert actual == pin['sha256'], pin['path']
        count = 0
        for line in p.read_text().splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            if isinstance(row['meta'], str):
                row['meta'] = json.loads(row['meta'])
            split = row['meta']['split']
            sources[split].add(str(row['meta']['source_id']))
            splits[split] += 1
            rows += 1
            count += 1
            inspect(row, '$', row['id'], pin['path'])
        assert count == pin['rows']
        files.append(dict(path=pin['path'], sha256=actual, rows=count))
    assert len(files) == original['metadata_files_verified']
    assert rows == original['catalog']['rows']
    result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        dataset=receipt['dataset'], revision=receipt['revision'],
        metadata_root=str(meta), metadata_receipt_sha256=sha(receipt_path),
        original_audit=dict(path=str(original_audit_path), sha256=sha(original_audit_path)),
        metadata_files_verified=len(files), rows_scanned=rows,
        rows_by_split=dict(splits), sources_by_split={k:len(v) for k,v in sources.items()},
        fields=dict(sorted(schemas.items())), hash_named_fields=hash_keys,
        sha256_value_candidates=hex_values,
        independently_expected_audio_sha256_present=bool(hash_keys or hex_values),
        status='NO_EXPECTED_AUDIO_SHA256_IN_VERIFIED_METADATA' if not hash_keys and not hex_values else 'REVIEW_CANDIDATES',
        files=files, audio_accessed=False, downloads=0, new_jobs=0, metric_calls=0,
        loader=dict(path='scripts/v20/parquet_worker.py', sha256=sha('scripts/v20/parquet_worker.py'),
                    behavior='Computes original_flac_sha256 and wav_sha256 after retrieval; does not compare them with an expected audio digest from metadata.'),
        limitation='This does not prove the audio is corrupt or globally unverifiable. It establishes that the specified metadata cannot supply the required expected per-audio SHA256. Revision/row matching and post-download receipt hashes are different checks.')
    dest = original_audit_path.parents[2]/'v21/audio-hash-contract'
    dest.mkdir(parents=True, exist_ok=False)
    (dest/'audit.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('files','fields')}))


if __name__ == '__main__':
    main()
