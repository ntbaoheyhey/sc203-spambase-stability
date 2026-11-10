"""Metadata-only, deterministic, source-disjoint FGD cohorts; never read audio."""
from pathlib import Path
import collections
import csv
import hashlib
import json
import re
import subprocess
import sys

sys.path[:0] = ['src', 'scripts/v21', 'scripts/v20']
from phase_r_step import reenter, progress, checkpoint, utc
from sonic_refine.common import sha, DATA_REV, DATASET
from sonic_refine.data import catalog
from s2_lite import ATTRS

SEED = 20261111
ROOT = Path('outputs/v16_20261108T162135Z')
OUT = ROOT/'v21/fgd-data-v1'


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def identities(value, known_rows, key=''):
    found = set()
    if isinstance(value, dict):
        for name, item in value.items():
            if name in ('metrics', 'scores', 'means', 'degradation_tracking'):
                continue
            if name == 'source_id' and isinstance(item, (str, int)):
                found.add(str(item))
            elif name in ('source_ids', 'sources', 'excluded_source_ids') and isinstance(item, list):
                found.update(str(s) for s in item if isinstance(s, (str, int)))
            if name in ('id', 'sample_id') and str(item) in known_rows:
                found.add(known_rows[str(item)])
            found.update(identities(item, known_rows, name))
    elif isinstance(value, list):
        for item in value:
            if isinstance(item, str) and item in known_rows:
                found.add(known_rows[item])
            else:
                found.update(identities(item, known_rows, key))
    return found


def rank(role, value):
    return hashlib.sha256(f'{SEED}:{role}:{value}'.encode()).hexdigest()


def draw(pool, count, role):
    tags = {sid: {tag for r in rs for tag in r['specifics']} for sid, rs in pool.items()}
    prevalence = collections.Counter(tag for labels in tags.values() for tag in labels)
    strata = collections.defaultdict(list)
    for sid, labels in tags.items():
        chosen = min(labels, key=lambda a: (prevalence[a], rank(role, sid+':'+a)))
        strata[chosen].append(sid)
    target = {a: 1 + (count-len(strata))*len(group)/len(pool) for a, group in strata.items()}
    quota = {a: int(n) for a, n in target.items()}
    for a in sorted(target, key=lambda a: (-(target[a]-quota[a]), a))[:count-sum(quota.values())]:
        quota[a] += 1
    chosen = []
    for tag, group in sorted(strata.items()):
        assert len(group) >= quota[tag]
        chosen.extend(sorted(group, key=lambda sid: rank(role, sid))[:quota[tag]])
    assert len(chosen) == len(set(chosen)) == count
    coverage = {tag: sum(tag in tags[sid] for sid in chosen) for tag in ATTRS}
    assert min(coverage.values()) >= 1, coverage
    return sorted(chosen, key=lambda sid: rank(role, sid)), quota, coverage


reenter()
progress('PRE-STEP 5e/train metadata manifests: authority=AUTHORIZATION.md amendment-2 and fix-3 queue; duplicate check=no fgd-data-v1 directory, metadata-only cohort inventory and existing v20 exclusions; account=none/GPU=0. Verify all metadata hashes, exclude recorded cohorts, draw 570/64/32 sources with seed 20261111 and all 19 labels; no audio or scoring.')
progress('Operational deviation: one local read-only poll wrapper raced a STATE checkpoint and was refused before Kaggle access; checkpoint completed, then the poll succeeded serially. No remote job or metric was repeated; fix-1 local tooling rule applies.')
assert not OUT.exists()
OUT.mkdir()
meta = Path('../sonicmaster-kaggle/.qa/sonic-metadata')
prior = json.loads((ROOT/'v20b/data/audit.json').read_text())
assert sha(meta/'receipt.json') == prior['metadata_receipt_sha256']
receipt = json.loads((meta/'receipt.json').read_text())
assert receipt['revision'] == DATA_REV
for item in receipt['files']:
    assert sha(meta/item['path']) == item['sha256']
rows, full_audit = catalog(meta)
index = {r['id']: r['source_id'] for r in rows}
all_sources = {r['source_id'] for r in rows}
excluded = set(prior['excluded_source_ids'])
inventory = []
paths = set()
raw = subprocess.check_output(['rg', '--files', '--hidden', '--no-ignore', 'configs', 'outputs'], text=True)
for name in raw.splitlines():
    p = Path(name)
    if (('manifest' in p.name or p.name.startswith(('split', 'cohort')))
        and p.suffix in ('.json', '.jsonl', '.csv') and OUT not in p.parents):
        paths.add(p)
paths.update(Path(pin['path']) for pin in prior['prior_cohort_pins'])
paths.update([ROOT/'v20b/data/dev.json', ROOT/'v20b/data/fresh-test.json',
              ROOT/'v20c/ablation-manifest.json', ROOT/'v20b/data/audit.json'])
for p in sorted(paths):
    if p.suffix == '.csv':
        with p.open() as stream:
            value = list(csv.DictReader(stream))
    elif p.suffix == '.jsonl':
        value = [json.loads(line) for line in p.read_text().splitlines() if line.strip()]
    else:
        value = json.loads(p.read_text())
    ids = identities(value, index) & all_sources
    excluded.update(ids)
    inventory.append(dict(path=str(p), sha256=sha(p), source_ids=sorted(ids)))
by = collections.defaultdict(list)
for row in rows:
    if row['official_split'] == 'train' and row['source_id'] not in excluded:
        by[row['source_id']].append(row)
assert all(len(group) == 7 and all(set(r['specifics']) <= set(ATTRS) for r in group) for group in by.values())
original_pool_size = len(by)
splits = {}
selected = set()
for role, count in [('fgd-train', 570), ('fgd-dev', 64), ('fgd-select', 32)]:
    sources, quotas, coverage = draw(by, count, role)
    manifest_rows = [dict(row, role=role) for sid in sources for row in sorted(by[sid], key=lambda row: row['id'])]
    assert not set(sources) & (excluded | selected)
    assert all(row['official_split'] == 'train' for row in manifest_rows)
    for row in manifest_rows:
        row['metadata_row_sha256'] = hashlib.sha256(json.dumps(row, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    p = OUT/(role+'.json')
    put(p, dict(schema='sc203-fgd-metadata-v1', dataset=DATASET, dataset_revision=DATA_REV,
        seed=SEED, role=role, sources=count, samples=len(manifest_rows), source_coverage=coverage,
        rows=manifest_rows, audio_accessed=False, metric_calls=0))
    splits[role] = dict(path=str(p), sha256=sha(p), source_count=count, samples=len(manifest_rows),
        source_ids=sources, source_coverage=coverage, stratum_quotas=quotas,
        shard_count=len({r['shard'] for r in manifest_rows}))
    selected.update(sources)
    for sid in sources:
        del by[sid]
put(OUT/'cohort-inventory.json', dict(utc=utc(), inspected_files=inventory,
    excluded_source_ids=sorted(excluded), read_identity_fields_only=True,
    selection_used_metric_values=False, scope='all SC203 configs/outputs manifest, split, cohort JSON/JSONL/CSV including ignored files; prior pinned exclusions and v20 data manifests'))
audit = dict(utc=utc(), status='PASS_METADATA_ONLY_NOT_AUDIO', dataset_revision=DATA_REV,
    seed=SEED, metadata_files_verified=len(receipt['files']), metadata_receipt_sha256=sha(meta/'receipt.json'),
    catalog=full_audit, prior_audit=dict(path=str(ROOT/'v20b/data/audit.json'), sha256=sha(ROOT/'v20b/data/audit.json')),
    cohort_inventory_sha256=sha(OUT/'cohort-inventory.json'), cohort_files_inspected=len(inventory),
    available_train_sources_before_selection=original_pool_size, excluded_sources=len(excluded),
    splits=splits, cross_split_sources=0, overlap_prior_cohorts=0, validation_or_test_sources_used=0,
    audio_accessed=False, metric_calls=0, new_gpu_hours=0)
put(OUT/'audit.json', audit)
progress('RESULT 5e/train metadata manifests: 570/64/32 disjoint official-train sources, all seven variants and all 19 labels in each split; prior cohort overlap zero, metadata hashes PASS. Evidence='+str(OUT/'audit.json')+'; audio not downloaded.')
checkpoint('v21 freeze source-disjoint FGD metadata manifests',
    'Resolve required shard paths, sizes and LFS hashes at the pinned HF revision; commit provenance before any audio. Continue original Phase R jobs.', [OUT])
print(json.dumps(dict(status=audit['status'], cohort_files_inspected=len(inventory),
    available_train_sources=original_pool_size, splits={k:{p:v[p] for p in ['source_count','samples','shard_count','source_coverage']} for k,v in splits.items()}), indent=2))
