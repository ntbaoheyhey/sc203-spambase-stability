"""Prepare v2 from pure-train stored shards, preserving the unused v1 evidence."""
from pathlib import Path
import ast
import collections
import hashlib
import json
import sys
sys.path[:0] = ['src', 'scripts/v21', 'scripts/v20']
from phase_r_step import reenter, progress, checkpoint, utc
from sonic_refine.data import catalog
from sonic_refine.common import DATASET, DATA_REV, sha
from s2_lite import ATTRS

ROOT = Path('outputs/v16_20261108T162135Z/v21')
OUT = ROOT/'fgd-data-v2'
LFS = ROOT/'fgd-lfs-v2'
SEED = 20261111

# Reuse only the pure deterministic helpers from the exact executed v1 producer.
# Its main block cannot run or rewrite v1 when parsed this way.
source = Path('.qa/v21/scripts/prepare_fgd_manifests.py').read_text()
syntax = ast.parse(source)
helpers = ast.Module(body=[node for node in syntax.body if isinstance(node, ast.FunctionDef)
                          and node.name in {'put', 'rank', 'draw'}], type_ignores=[])
exec(compile(helpers, '<v1-pure-selection-helpers>', 'exec'))

reenter()
progress('PRE-STEP 5e/pure-train-shard metadata alternative: authority=AUTHORIZATION.md amendment-2 and fix-3 allowed alternatives; duplicate check=v1 has no audio/training/metrics and remains immutable, v2 absent; account=none/GPU=0. Restrict prospective source pool by stored-shard split composition only, preserve seed/counts/stratification and exclude v1 as a recorded cohort. No outcome-based selection.')
assert not OUT.exists() and not LFS.exists()
OUT.mkdir()
LFS.mkdir()
meta = Path('../sonicmaster-kaggle/.qa/sonic-metadata')
v1_audit = json.loads((ROOT/'fgd-data-v1/audit.json').read_text())
assert sha(meta/'receipt.json') == v1_audit['metadata_receipt_sha256']
receipt = json.loads((meta/'receipt.json').read_text())
for pin in receipt['files']:
    assert sha(meta/pin['path']) == pin['sha256']
rows, catalog_audit = catalog(meta)
composition = collections.defaultdict(collections.Counter)
by = collections.defaultdict(list)
for row in rows:
    composition[row['shard']][row['official_split']] += 1
    if row['official_split'] == 'train':
        by[row['source_id']].append(row)
inventory = json.loads((ROOT/'fgd-data-v1/cohort-inventory.json').read_text())
excluded = set(inventory['excluded_source_ids'])
for pin in v1_audit['splits'].values():
    assert sha(pin['path']) == pin['sha256']
    excluded.update(pin['source_ids'])
pure = {shard for shard, counts in composition.items() if set(counts) == {'train'}}
pool = {sid: group for sid, group in by.items() if sid not in excluded
        and len(group) == 7 and all(row['shard'] in pure for row in group)}
pool_size = len(pool)
splits = {}
selected = []
for role, count in [('fgd-train', 570), ('fgd-dev', 64), ('fgd-select', 32)]:
    sources, quotas, coverage = draw(pool, count, role)
    manifest_rows = [dict(row, role=role) for sid in sources for row in sorted(pool[sid], key=lambda r: r['id'])]
    for row in manifest_rows:
        row['metadata_row_sha256'] = hashlib.sha256(json.dumps(row, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    p = OUT/(role+'.json')
    put(p, dict(schema='sc203-fgd-metadata-v2', dataset=DATASET, dataset_revision=DATA_REV, seed=SEED,
        role=role, sources=count, samples=len(manifest_rows), source_coverage=coverage,
        rows=manifest_rows, audio_accessed=False, metric_calls=0,
        eligibility='all seven variants in stored shards containing official-train rows only'))
    splits[role] = dict(path=str(p), sha256=sha(p), source_count=count, samples=len(manifest_rows),
        source_ids=sources, source_coverage=coverage, stratum_quotas=quotas)
    selected.extend(manifest_rows)
    for sid in sources:
        del pool[sid]
expected_v1 = json.loads((ROOT/'fgd-lfs-v1/expected.json').read_text())
files = {}
for page in expected_v1['metadata_pages']:
    assert sha(page['path']) == page['sha256']
    for item in json.loads(Path(page['path']).read_text()):
        if item['type'] == 'file':
            files[item['path']] = item
pins = []
for shard in sorted({r['shard'] for r in selected}):
    assert shard in pure
    item = files[shard]
    assert item['lfs']['size'] == item['size']
    cohort_rows = [r for r in selected if r['shard'] == shard]
    pins.append(dict(path=shard, size=item['size'], expected_sha256=item['lfs']['oid'],
        provenance='HF revision-pinned API LFS oid; EXPECTED, bytes not fetched',
        stored_shard_official_rows=dict(composition[shard]), whole_shard_download_allowed=True,
        selected_row_ids=[r['id'] for r in cohort_rows], roles=sorted({r['role'] for r in cohort_rows})))
audit = dict(utc=utc(), status='PASS_METADATA_ONLY_NOT_AUDIO', dataset_revision=DATA_REV, seed=SEED,
    metadata_files_verified=len(receipt['files']), metadata_receipt_sha256=sha(meta/'receipt.json'),
    prior_inventory=dict(path=str(ROOT/'fgd-data-v1/cohort-inventory.json'),sha256=sha(ROOT/'fgd-data-v1/cohort-inventory.json')),
    excluded_source_ids=sorted(excluded), supersedes_for_future_use=str(ROOT/'fgd-data-v1/audit.json'),
    reason='v1 whole-shard hash verification would fetch unselected validation/test audio; v2 excludes mixed shards before any audio or outcomes',
    unused_v1_preserved=True, pure_train_shards_available=len(pure), eligible_sources=pool_size,
    splits=splits, cross_split_sources=0, overlap_prior_cohorts=0, validation_or_test_sources_used=0,
    audio_accessed=False, metric_calls=0, new_gpu_hours=0)
put(OUT/'audit.json', audit)
put(LFS/'expected.json', dict(utc=utc(), status='EXPECTED_LFS_PROVENANCE_COMMITTED_BEFORE_AUDIO',
    dataset=DATASET, dataset_revision=DATA_REV, cohort_audit=dict(path=str(OUT/'audit.json'),sha256=sha(OUT/'audit.json')),
    metadata_pages=expected_v1['metadata_pages'], files=pins, file_count=len(pins),
    total_stored_bytes=sum(pin['size'] for pin in pins), mixed_split_shards=0,
    stored_bytes_verified=False, audio_downloaded=False))
for name in ['prepare_fgd_manifests.py', 'prepare_fgd_train_only_alternative.py']:
    (OUT/name).write_bytes(Path('.qa/v21/scripts', name).read_bytes())
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## '+utc()+' — mixed-shard alternative prepared\n\n'
        '- Item: v1 retrieval stays parked and its manifests are unchanged.\n'
        '- Evidence: '+str(OUT/'audit.json')+' and '+str(LFS/'expected.json')+'; v2 has 570/64/32 disjoint sources, all 19 types, all seven variants, and zero mixed-split stored shards.\n'
        '- Attempts: metadata-only v2 pool restriction, same seed/stratifier/counts; every v1 source is also excluded as a recorded cohort. No audio or metric has been used by either version.\n'
        '- Next alternative: use v2 for prospective gated bundles after storage/session profiling; retain v1 as an unused design receipt.\n'
        '- User decision: none for this safe preparation alternative. No change to scientific gates or provenance guarantees.\n')
with Path('docs/v21/FGD_DESIGN.md').open('a') as stream:
    stream.write('\n## Metadata-provenance amendment — '+utc()+'\n\n'
        'The unused v1 source manifests require 342 mixed-split stored shards; whole-file LFS verification would fetch new validation/test audio. They are preserved and parked. The prospective v2 manifests restrict eligibility to sources whose seven variants all lie in train-only stored shards; they retain seed 20261111, 570/64/32 source counts, all 19 types and source disjointness, additionally excluding all v1 sources. No audio or outcome motivated this metadata-only change. Active prospective evidence: `'+str(OUT/'audit.json')+'` and `'+str(LFS/'expected.json')+'`. Full stored-shard bytes total '+str(sum(pin['size'] for pin in pins))+'; no download to the Mac is planned or performed.\n')
progress('RESULT 5e/pure-train-shard alternative: metadata v2 and LFS expected pins complete; v1 preserved, no audio or metrics. Eligible sources='+str(pool_size)+', required shards='+str(len(pins))+'; split counts unchanged.')
checkpoint('v21 prepare provenance-safe train-only shard cohorts',
    'Prepare gated F0 bundle and synthetic pinned-runtime bootstrap; continue original Phase R jobs and collect terminal results only.',
    [OUT, LFS, 'docs/v21/BLOCKED.md', 'docs/v21/FGD_DESIGN.md'])
print(json.dumps(dict(status=audit['status'], eligible_sources=pool_size, required_shards=len(pins),
    stored_bytes=sum(pin['size'] for pin in pins), minimum_type_source_coverage={k:min(v['source_coverage'].values()) for k,v in splits.items()}), indent=2))
