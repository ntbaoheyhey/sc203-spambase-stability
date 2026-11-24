"""Verify the immutable teammate handoff without recomputing any metric."""
from common import *
import csv
from collections import Counter

ctx = launch('ingest-run1400-inventoryfix', 'scripts/v16/ingest_run1400.py',
             parameters={'owner': 'teammate', 'metric_recompute': False})
root = OUT/'local-only/run1400_handoff_light'
files = []
for path in sorted(root.rglob('*')):
    if path.is_file():
        files.append(dict(artifact(path), bytes=path.stat().st_size))
declared = list(csv.DictReader((root/'FILE_MANIFEST.csv').open(encoding='utf-8-sig')))
checks = []
for row in declared:
    rel = Path(row['relative_path'])
    assert not rel.is_absolute() and '..' not in rel.parts
    path = root/rel
    actual = sha(path)
    checks.append({'path': str(rel), 'sha256': actual,
                   'pass': actual == row['sha256'] and path.stat().st_size == int(row['bytes'])})
assert all(r['pass'] for r in checks), 'Package manifest mismatch; do not proceed'
manifest = list(csv.DictReader((root/'manifest1400.csv').open(encoding='utf-8-sig')))
inventory = list(csv.DictReader((root/'sonicmaster_wav/audio_inventory.csv').open(encoding='utf-8-sig')))
counts = Counter(r['source_id'] for r in manifest)
assert len(manifest) == 1400 and len(counts) == 200 and set(counts.values()) == {7}
assert {r['split'] for r in manifest} == {'test'}
assert len(inventory) == 5600 and len({(r['sample_id'], r['branch']) for r in inventory}) == 5600
assert Counter(r['branch'] for r in inventory) == {b:1400 for b in ['input','vae','sonicmaster','clean']}
assert all(int(r['frames']) == (1323000 if r['branch'] in ('input','clean') else 1320960) and r['subtype'] == 'PCM_16' for r in inventory)
locks = [read(root/f'config/infer_{i}_run_lock.json') for i in range(1,5)]
assert all(x == locks[0] for x in locks)
put(OUT/'run1400-ingest.json', {'utc': now(), 'status': 'verified_light_package',
    'owner': 'teammate', 'device': 'Kaggle GPU (teammate)', 'files': files,
    'declared_file_checks': checks, 'samples':1400,'sources':200,'wav_expected':5600,
    'wav_verified':0,'config':locks[0], 'metrics_recomputed':False})
record(ctx,'v16_run1400_ingest',[OUT/'run1400-ingest.json'],owner='teammate',
       split='official_test', seed=0, device='Kaggle GPU (teammate)')
print(json.dumps({'package_verified':True,'files':len(files),'samples':1400,'wav_expected':5600}))
