"""Verify EXT audio metadata and preserved records without local audio reads."""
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
    assert job.startswith('c3-v33-ext-clean-') and '/' not in job
    folder = Path('outputs/lanes/c3/jobs') / job
    m = json.loads((folder / 'manifest.json').read_text())
    assert m['status'] == 'COMPLETE' and m['private_verified']
    raw = (folder / 'run.py').read_bytes()
    assert sha(raw) == m['script_sha256']
    assert subprocess.check_output(['git', 'show', m['submission_commit'] + ':' + str(folder / 'run.py')]) == raw
    tree = ast.parse(raw)
    blob = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'BLOB' for t in n.targets))
    payload = json.loads(zlib.decompress(base64.b64decode(blob))); spec = payload['spec']
    for path, source in payload['files'].items():
        assert sha(source.encode()) == spec['source_hashes'][path]
        assert subprocess.check_output(['git', 'show', spec['code_commit'] + ':' + path]) == source.encode()
    for pin in m['outputs']:
        data = Path(pin['path']).read_bytes()
        assert len(data) == pin['bytes'] and sha(data) == pin['sha256']
    path = folder / 'collected' / m['result_path']; result = json.loads(path.read_text())
    assert result['status'] in {'PARTIAL_CHECKPOINT', 'COMPLETE'} and result['split'] == 'EXT'
    for key in ['usage', 'dataset', 'license', 'source_hashes']:
        assert result[key] == spec[key]
    assert result['usage'] == 'evaluation_only_after_system_freeze'
    assert result['model_calls'] == result['metric_calls'] == result['degradation_calls'] == 0
    assert result['protected_data_used'] is False and result['local_mac_audio'] is False
    assert result['n_complete'] == len(result['items'])
    if 'membership_titles' not in result:
        # A resumed run may checkpoint the preserved prefix before the archive
        # is readable. Verify that prefix without claiming a fresh archive audit.
        assert result['status'] == 'PARTIAL_CHECKPOINT' and spec.get('resume')
        pin = spec['resume']; prior_path = Path(pin['local_result_path'])
        assert sha(prior_path.read_bytes()) == pin['result_sha256']
        prior = json.loads(prior_path.read_text())
        assert result['items'] == prior['items'] and result['n_complete'] == prior['n_complete'] > 0
        assert result['n_requested'] == prior['n_requested'] == 100
        assert result['resume'] == dict(pin, n_resumed=prior['n_complete'])
        assert result['failures'] and all(f['stage'] == 'archive_download' for f in result['failures'])
        assert not result['ineligible'] and 'archive_verified' not in result
        records = []
        for item in result['items']:
            rel = Path('items') / item['source_id'] / 'record.json'
            data = (path.parent / rel).read_bytes()
            assert data == (prior_path.parent / rel).read_bytes()
            assert sha(data) == item['record_sha256']
            records.append(dict(source_id=item['source_id'], record_sha256=sha(data)))
        receipt = dict(status='VERIFIED_EXT_PRESERVED_PREFIX_AFTER_TRANSPORT_FAILURE',
                       verified_utc=datetime.now(timezone.utc).isoformat(), kernel_ref=m['kernel_ref'],
                       version=m['version'], submission_commit=m['submission_commit'],
                       result_sha256=sha(path.read_bytes()), parent_result_sha256=pin['result_sha256'],
                       n_candidates=100, n_complete=result['n_complete'], n_new=0, records=records,
                       failures=result['failures'], fresh_archive_verified=False,
                       local_audio_or_tensor_read=False, model_or_metric_calls=0,
                       degradation_generated=False, usage=spec['usage'])
        target = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
        target.write_text(json.dumps(receipt, indent=2) + '\n')
        print(json.dumps({k: v for k, v in receipt.items() if k != 'records'}))
        return
    assert result['n_requested'] == len(result['membership_titles']) == 100
    assert result['membership_titles'] == sorted(set(result['membership_titles']))
    assert sha(json.dumps(result['membership_titles'], ensure_ascii=False).encode()) == result['membership_sha256']
    archive = result['archive_verified']
    assert archive['bytes'] == spec['archive']['bytes'] and archive['md5'] == spec['archive']['md5']
    assert len(archive['sha256']) == 64
    preserved = {}
    if spec.get('resume'):
        pin = spec['resume']; prior = Path(pin['local_result_path'])
        assert sha(prior.read_bytes()) == pin['result_sha256']
        preserved = {r['source_id']: r for r in json.loads(prior.read_text())['items']}
        assert result['resume'] == dict(pin, n_resumed=len(preserved))
    ids = set(); records = []
    for item in result['items']:
        sid = item['source_id']
        assert sid not in ids and item['title'] in result['membership_titles']; ids.add(sid)
        assert sid == 'EXT_MUSDBHQ_' + sha(item['title'].encode())[:20]
        rp = path.parent / 'items' / sid / 'record.json'; data = rp.read_bytes()
        assert sha(data) == item['record_sha256']; record = json.loads(data)
        assert record['source_id'] == sid and record['title'] == item['title']
        for key in ['dataset', 'license', 'usage']:
            assert record[key] == spec[key]
        if sid in preserved:
            assert item == preserved[sid]
            assert record['source_hashes'] == spec['resume']['source_hashes']
        else:
            assert record['source_hashes'] == spec['source_hashes']
        assert record['split'] == 'EXT' and record['original_dataset_split'] == 'train'
        assert record['frames'] == 1323000 and record['sample_rate'] == 44100 and record['channels'] == 2
        assert 0 <= record['crop_start'] <= record['original_frames'] - record['frames']
        assert record['seed'] == spec['seed']
        assert record['crop_seed'] == int.from_bytes(hashlib.sha256((str(spec['seed']) + ':' + item['title']).encode()).digest()[:8], 'big')
        assert record['vocal_reference_kind'] == 'original_stem'
        assert record['artifact_gain_or_alignment_fit'] is False and record['degradation_generated'] is False
        assert len(record['files']) == 2 and {f['role'] for f in record['files']} == {'C', 'VOCAL_TRUE'}
        for file in record['files']:
            assert file['subtype'] == 'FLOAT' and file['bytes'] > 0
            assert all(len(file[k]) == 64 for k in ['sha256', 'pcm_float32_sha256', 'original_file_sha256'])
        records.append(dict(source_id=sid, record_sha256=sha(data)))
    excluded = result.get('ineligible', [])
    for item in excluded:
        assert item['source_id'] not in ids and item['title'] in result['membership_titles']; ids.add(item['source_id'])
        assert item['reason'] == 'SOURCE_SHORTER_THAN_1323000_FRAMES'
        assert all(g['frames'] < 1323000 and g['sample_rate'] == 44100 and g['channels'] == 2 for g in item['geometry'])
    complete = result['n_complete'] + len(excluded) == 100 and not result['failures']
    assert (result['status'] == 'COMPLETE') == complete
    receipt = dict(status='VERIFIED_EXT_METADATA_COMPLETE' if complete else 'VERIFIED_EXT_METADATA_PARTIAL',
                   verified_utc=datetime.now(timezone.utc).isoformat(), kernel_ref=m['kernel_ref'], version=m['version'],
                   result_sha256=sha(path.read_bytes()), submission_commit=m['submission_commit'],
                   n_candidates=100, n_complete=result['n_complete'], n_ineligible=len(excluded),
                   failures=result['failures'], records=records, archive_verified=archive,
                   local_audio_or_tensor_read=False, model_or_metric_calls=0, degradation_generated=False,
                   usage=spec['usage'], consumer_pcm_checks='PENDING_ON_KAGGLE')
    target = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    target.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({k: v for k, v in receipt.items() if k != 'records'}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('job'); verify(parser.parse_args().job)
