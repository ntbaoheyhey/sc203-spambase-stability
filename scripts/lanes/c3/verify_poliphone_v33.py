"""Verify collected IR metadata against the submitted package; no array reads."""
import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verify(job):
    assert job.startswith('c3-v33-ext-mic-ir-') and '/' not in job
    folder = Path('outputs/lanes/c3/jobs') / job
    manifest = json.loads((folder / 'manifest.json').read_text())
    assert manifest['status'] == 'COMPLETE' and manifest['private_verified']
    raw = (folder / 'run.py').read_bytes()
    assert sha(raw) == manifest['script_sha256']
    assert subprocess.check_output(['git', 'show', manifest['submission_commit'] + ':' + str(folder / 'run.py')]) == raw
    blob = next(ast.literal_eval(node.value) for node in ast.parse(raw).body
                if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'BLOB' for t in node.targets))
    payload = json.loads(zlib.decompress(base64.b64decode(blob)))
    spec = payload['spec']
    for path, source in payload['files'].items():
        assert sha(source.encode()) == spec['source_hashes'][path]
        assert subprocess.check_output(['git', 'show', spec['code_commit'] + ':' + path]) == source.encode()
    for pin in manifest['outputs']:
        data = Path(pin['path']).read_bytes()
        assert len(data) == pin['bytes'] and sha(data) == pin['sha256']
    result_path = folder / 'collected' / manifest['result_path']
    result = json.loads(result_path.read_text())
    assert result['status'] == 'COMPLETE' and not result['failures']
    assert result['n_complete'] == result['n_requested'] == len(result['items']) == 20
    for key in ['license', 'archive', 'usage', 'source_hashes']:
        assert result[key] == spec[key]
    assert result['license']['id'] == 'cc-by-4.0' and result['usage'] == 'EXT_evaluation_only'
    assert result['model_calls'] == result['metric_calls'] == result['degradation_calls'] == 0
    assert result['local_mac_arrays'] is False and result['whole_archive_md5_verified'] is False
    assert result['training_asset_byte_equality'].startswith('Unknown:')
    assert [item['index'] for item in result['items']] == list(range(20))
    records = []
    for item, expected in zip(result['items'], spec['assets']):
        assert item['index'] == expected['index'] and item['name'] == expected['name']
        path = result_path.parent / 'items' / item['name'] / 'record.json'
        assert sha(path.read_bytes()) == item['record_sha256']
        record = json.loads(path.read_text())
        assert all(record[key] == value for key, value in expected.items())
        assert record['sha256'] == item['file_sha256'] and len(record['sha256']) == 64
        assert record['bytes'] == record['member']['bytes'] == 24128
        assert record['shape'] == [3000] and record['dtype'] == 'float64'
        assert record['preprocessing'] == 'none'
        assert record['license'] == spec['license'] and record['source_hashes'] == spec['source_hashes']
        records.append(dict(index=item['index'], name=item['name'], record_sha256=item['record_sha256'],
                            file_sha256=record['sha256'], bytes=record['bytes']))
    assert len({row['name'] for row in records}) == 20
    for receipt in result['range_receipts']:
        assert 0 <= receipt['start'] <= receipt['end'] < spec['archive']['bytes']
        assert receipt['bytes'] == receipt['end'] - receipt['start'] + 1 <= 8_000_000
        assert len(receipt['sha256']) == 64
    receipt = dict(status='VERIFIED_IR_METADATA_COMPLETE', verified_utc=datetime.now(timezone.utc).isoformat(),
                   kernel_ref=manifest['kernel_ref'], version=manifest['version'],
                   submission_commit=manifest['submission_commit'], result_sha256=sha(result_path.read_bytes()),
                   n_complete=20, records=records, license=result['license'], usage=result['usage'],
                   remote_member_bytes=sum(row['bytes'] for row in records),
                   remote_range_bytes=sum(row['bytes'] for row in result['range_receipts']),
                   array_reads_on_mac=0, model_or_metric_calls=0, whole_archive_md5_verified=False,
                   training_asset_byte_equality=result['training_asset_byte_equality'],
                   consumer_array_checks='PENDING_ON_KAGGLE')
    target = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    target.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({key: value for key, value in receipt.items() if key != 'records'}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('job')
    verify(parser.parse_args().job)
