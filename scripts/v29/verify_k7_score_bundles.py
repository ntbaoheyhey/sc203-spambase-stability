"""Verify bundle provenance metadata; payload is rehashed on Kaggle at use."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path[:0] = ['scripts/v25', 'scripts/v24']
from prepare_t0 import unpack


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify(folder):
    manifest = read(folder/'manifest.json')
    assert manifest['status'] == 'COMPLETE' and manifest['end_utc'] and manifest['private_verified']
    assert sha(folder/'run.py') == manifest['script_sha256']
    old = subprocess.check_output(['git','show',manifest['submission_commit']+':'+str(folder/'run.py')])
    assert hashlib.sha256(old).hexdigest() == manifest['script_sha256']
    bundle = unpack(folder/'run.py'); spec = bundle['spec']
    assert {k:hashlib.sha256(v.encode()).hexdigest() for k,v in bundle['files'].items()} == manifest['source_hashes']
    metadata = read(folder/'kernel-metadata.json')
    assert metadata['is_private'] and not metadata['enable_gpu'] and not metadata['enable_internet']
    assert not metadata['dataset_sources']
    assert metadata['kernel_sources'] == [p['ref'] for p in spec['parts']]
    for pin in manifest['inputs']:
        path = Path(pin['ref'])
        if path.exists() and sha(path) == pin['sha256']: continue
        old = subprocess.check_output(['git','show',manifest['submission_commit']+':'+str(path)])
        assert hashlib.sha256(old).hexdigest() == pin['sha256']
    for pin in manifest['outputs']:
        assert sha(pin['path']) == pin['sha256'] and Path(pin['path']).stat().st_size == pin['bytes']
    rp = folder/'collected'/manifest['result_path']; result = read(rp)
    assert any(p['path'] == str(rp) for p in manifest['outputs'])
    assert result['status'] == 'COMPLETE_K7_SAME_OWNER_SCORE_BUNDLE'
    assert result['owner'] == manifest['account'] == spec['account'] == 'tietietie'
    assert result['source_ids'] == spec['source_ids'] and len(set(result['source_ids'])) == 16
    assert result['score_source_hashes'] == spec['score_source_hashes']
    assert result['cohort_sha256'] == spec['cohort_sha256']
    assert result['evaluator_binding'] == spec['evaluator_binding']
    assert result['byte_copy_only'] and result['cross_account_transport'] is False
    assert result['model_calls'] == result['metric_calls'] == result['bootstrap_calls'] == 0
    assert result['official_split'] == 'train' and result['fresh_test_accessed'] is False
    assert len(result['parts']) == len(spec['parts']) == 16
    checked = 0
    for expected, actual in zip(spec['parts'],result['parts']):
        assert {k:actual[k] for k in expected} == expected
        job = expected['ref'].split('/')[1].removeprefix('sc203-')
        proof = read(Path('outputs/v29/provenance/k7_collections')/(job+'.json'))
        original = Path('outputs/v25/jobs')/job/'collected/stitch-score/result.json'
        original_result = read(original)
        assert sha(original) == expected['sha256'] == proof['result_sha256']
        entries = [dict(path='result.json',sha256=expected['sha256'],bytes=original.stat().st_size),*original_result['files']]
        reported = [dict(path=p['original_path'],sha256=p['sha256'],bytes=p['bytes']) for p in actual['files']]
        assert reported == entries
        for entry in actual['files']:
            target = Path('score-payload')/expected['ref'].split('/')[1]/'stitch-score'/entry['original_path']
            assert entry['path'] == str(target)
        checked += len(entries)
    return dict(utc=datetime.now(timezone.utc).isoformat(),status='VERIFIED_K7_SAME_OWNER_SCORE_BUNDLE',
                ref=manifest['kernel_ref'],submission_commit=manifest['submission_commit'],result_sha256=sha(rp),
                source_ids=result['source_ids'],output_hashes=len(manifest['outputs']),copied_file_hash_records=checked,
                verification_scope='Metadata receipt verified locally; every copied byte rehashed by bundle worker and final aggregate on Kaggle',
                scientific_compute_local=False,cross_account_transport=False)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--latent',action='store_true');args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    prefix='v26-k7-latent' if args.latent else 'v26-k7'; verified=[]
    for folder in sorted(Path('outputs/v25/jobs').glob(prefix+'-aggregate-bundle-b*-r2')):
        manifest=read(folder/'manifest.json')
        if manifest['status']!='COMPLETE' or not manifest.get('end_utc'):continue
        path=Path('outputs/v29/provenance/k7_bundles')/(folder.name+'.json')
        if path.exists():continue
        receipt=verify(folder);path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(receipt,indent=2)+'\n');verified.append(folder.name)
    print(json.dumps(dict(newly_verified=verified,scientific_compute_local=False)))


if __name__=='__main__':main()
