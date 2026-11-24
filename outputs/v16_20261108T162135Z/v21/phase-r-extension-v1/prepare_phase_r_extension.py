"""Freeze the one registered extension from existing verified train shard caches."""
import ast
import collections
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['src', 'scripts/v21', 'scripts/v20']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from sonic_refine.data import catalog
from sonic_refine.common import DATA_REV
from s2_lite import ATTRS

SEED = 20261110
BASE = Path('outputs/v16_20261108T162135Z')
ROOT = BASE/'v21'
OUT = ROOT/'phase-r-extension-v1'

def committed(path):
    path = Path(path)
    assert subprocess.check_output(['git','show','HEAD:'+str(path)]) == path.read_bytes(), path

def put(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')

reenter()
trigger_path = ROOT/'phase-r-final-v1/analysis.json'
initial_path = BASE/'v20c/ablation-manifest.json'
for path in [trigger_path, initial_path, ROOT/'fgd-data-v2/audit.json', ROOT/'fgd-lfs-v2/expected.json']:
    committed(path)
trigger = read(trigger_path)
initial = read(initial_path)
assert trigger['decision_branch'] == 'REGISTERED_EXTENSION_REQUIRED'
assert trigger['extension_required'] and len(trigger['sources']) == 40
assert trigger['manifest_sha256'] == sha(initial_path)
assert not OUT.exists()
progress('PRE-STEP R/registered one-time extension manifest: authority=AUTHORIZATION.md v20c item 4, CAUSAL_ABLATION.md:24 and fix-3; duplicate check=original forty-source result/manifest immutable, no extension directory or submission, all FGD/prior sources excluded; account=none/GPU=0. Select sixty additional official-train sources by metadata only from already hash-verified cached shards. No audio transfer, metric call or FGD training.')
OUT.mkdir()
audit = read(ROOT/'fgd-data-v2/audit.json')
meta = Path('../sonicmaster-kaggle/.qa/sonic-metadata')
assert sha(meta/'receipt.json') == audit['metadata_receipt_sha256']
receipt = read(meta/'receipt.json')
assert receipt['revision'] == DATA_REV == initial['dataset_revision']
for pin in receipt['files']:
    assert sha(meta/pin['path']) == pin['sha256']
rows, catalog_audit = catalog(meta)
expected = {pin['path']:pin for pin in read(ROOT/'fgd-lfs-v2/expected.json')['files']}
cache_owners = []
cached = {}
for name in ['fgd-audio-dev-pilot']+['fgd-audio-dev-part-'+str(i) for i in range(1,5)]:
    folder = BASE/'v20b'/name
    result_path = folder/'collected/fgd-audio/result.json'
    for path in [result_path,folder/'metadata-collection.json',folder/'submission.json',folder/'spec.json']:
        committed(path)
    result = read(result_path)
    assert result['status'] == 'COMPLETE_VERIFIED_TRAIN_AUDIO'
    assert result['expected_lfs_sha256'] == sha(ROOT/'fgd-lfs-v2/expected.json')
    collection = read(folder/'metadata-collection.json')
    assert collection['status'] == 'COMPLETE'
    assert any(pin['path'] == str(result_path) and pin['sha256'] == sha(result_path) for pin in collection['files'])
    spec, submitted = read(folder/'spec.json'), read(folder/'submission.json')
    owner = dict(folder=str(folder),ref=spec['ref'],account=spec['account'],version=submitted['version'],
        result=dict(path=str(result_path),sha256=sha(result_path)),
        original_submission=dict(path=str(folder/'submission.json'),sha256=sha(folder/'submission.json')),
        script_sha256=spec['script_sha256'])
    cache_owners.append(owner)
    for transfer in result['transfers']:
        pin = expected[transfer['shard']]
        assert pin['whole_shard_download_allowed'] and set(pin['stored_shard_official_rows']) == {'train'}
        assert transfer['sha256'] == pin['expected_sha256'] and transfer['size'] == pin['size']
        assert transfer['shard'] not in cached
        cached[transfer['shard']] = dict(owner_ref=spec['ref'],owner_version=submitted['version'],
            stored_path=transfer['stored_path'],size=pin['size'],expected_sha256=pin['expected_sha256'],
            stored_shard_official_rows=pin['stored_shard_official_rows'],
            original_receipt=owner['result'])
excluded = set(audit['excluded_source_ids']) | set(initial['sources'])
for split in audit['splits'].values():
    assert sha(split['path']) == split['sha256']
    excluded.update(split['source_ids'])
by = collections.defaultdict(list)
for row in rows:
    if row['official_split'] == 'train':
        by[row['source_id']].append(row)
pool = {sid:rs for sid,rs in by.items() if sid not in excluded and len(rs) == 7
    and all(row['shard'] in cached for row in rs)}
assert len(pool) >= 60, 'Insufficient new complete sources in existing caches: park extension retrieval'
syntax = ast.parse(Path('.qa/v21/scripts/prepare_fgd_manifests.py').read_text())
pure = ast.Module(body=[node for node in syntax.body if isinstance(node,ast.FunctionDef)
    and node.name in {'rank','draw'}],type_ignores=[])
exec(compile(pure,'<metadata-only-stratifier>','exec'))
sources, quotas, coverage = draw(pool,60,'phase-r-extension')
assert len(sources) == len(set(sources)) == 60 and not set(sources) & excluded
extra = [dict(row,role='dev-extension') for sid in sources for row in sorted(pool[sid],key=lambda r:r['id'])]
for row in extra:
    row['metadata_row_sha256'] = hashlib.sha256(json.dumps(row,sort_keys=True,separators=(',',':')).encode()).hexdigest()
needed = sorted({row['shard'] for row in extra})
new_manifest = dict(schema='sc203-registered-ablation-extension-v1',dataset_revision=DATA_REV,seed=SEED,
    sources=sources,rows=extra,source_coverage=coverage,official_split='train',
    initial_manifest=dict(path=str(initial_path),sha256=sha(initial_path)),
    trigger=dict(path=str(trigger_path),sha256=sha(trigger_path)),
    selection='metadata-only multilabel stratification with seeded hash ranks, sixty new sources from existing verified pure-train cached shards; exclude all recorded FGD/prior cohorts',
    metric_calls=0,audio_accessed=False)
put(OUT/'new-sources.json',new_manifest)
combined = dict(initial)
combined.update(schema='sc203-registered-ablation-100-v1',sources=sorted(initial['sources']+sources),
    rows=initial['rows']+extra,parent=dict(path=str(initial_path),sha256=sha(initial_path)),
    extension=dict(path=str(OUT/'new-sources.json'),sha256=sha(OUT/'new-sources.json')),
    selection='initial forty unchanged plus one registered sixty-source metadata-only extension',
    source_coverage={tag:sum(any(tag in r['specifics'] for r in rs) for rs in [by[s] for s in initial['sources']+sources]) for tag in ATTRS},
    metric_calls=0,audio_accessed=False)
assert len(combined['sources']) == 100 and len(combined['rows']) == 700
assert combined['rows'][:len(initial['rows'])] == initial['rows']
put(OUT/'combined-manifest.json',combined)
cache_manifest = dict(utc=utc(),status='EXISTING_VERIFIED_SHARDS_ONLY_PENDING_MOUNT_REVERIFY',
    dataset_revision=DATA_REV,expected_lfs=dict(path=str(ROOT/'fgd-lfs-v2/expected.json'),sha256=sha(ROOT/'fgd-lfs-v2/expected.json')),
    original_owners=cache_owners,files=[dict(shard=name,**cached[name]) for name in needed],
    stored_bytes=sum(cached[name]['size'] for name in needed),hf_downloads=0,mac_audio_downloads=0,
    mount_requirement='Recompute entire shard SHA256 and size; compare all selected metadata rows; preserve first-seen decoded-clip receipts before generation')
put(OUT/'cache-provenance.json',cache_manifest)
summary = dict(utc=utc(),status='FROZEN_EXTENSION_METADATA_AND_EXISTING_CACHE_PINS',initial_sources=40,
    additional_sources=60,total_sources=100,total_samples=700,initial_bytes_preserved=True,
    candidate_sources=len(pool),excluded_sources=len(excluded),metadata_files_verified=len(receipt['files']),
    catalog=catalog_audit,seed=SEED,stratum_quotas=quotas,source_coverage=coverage,
    cached_shards_available=len(cached),required_shards=len(needed),cached_bytes=cache_manifest['stored_bytes'],
    fgd_overlap=0,prior_source_overlap=0,validation_or_test_sources=0,metric_calls=0,new_jobs=0,gpu_hours=0,
    triggers={k:dict(mean=v['mean'],threshold=v['threshold']) for k,v in trigger['hypotheses'].items() if v['within_extension_band']},
    limitations='Extension is conditioned on availability of existing pure-train shard caches; report this sampling restriction. It never reuses FGD train/dev/select sources or initial score requests.',
    next='Verify recipient cache access; prepare bounded source-disjoint materialization/generation/scoring owners under unchanged Phase R design; retain all original forty-source scores and aggregate once after complete audit.')
put(OUT/'audit.json',summary)
shutil.copyfile(__file__,OUT/Path(__file__).name)
doc = Path('docs/v21/PHASE_R_EXTENSION.md')
assert not doc.exists()
doc.write_text('# Registered one-time Phase R extension\n\n'
    'The initial forty-source analysis requires the preregistered extension because H1 and H4 lie within 0.01 of their effect thresholds. FGD remains closed. This is the single permitted extension to 100 official-train sources; there is no repeated optional enlargement.\n\n'
    'The initial 40 sources / 280 variants and all original scores remain unchanged. Sixty additional sources / 420 variants were frozen with metadata-only stratification, seed 20261110, across all 19 labels. They exclude every recorded prior cohort and both FGD manifest versions. The initial hypotheses, effect thresholds, source bootstrap, Holm family, interventions, scientific runtime and metric definitions remain unchanged.\n\n'
    'All needed raw Parquet shards already exist in five verified train-audio Kaggle outputs. Their pinned revision, LFS hashes, sizes and original owner/version receipts are recorded in `'+str(OUT/'cache-provenance.json')+'`. No new HF audio retrieval or Mac audio download is needed. Mounted bytes must be verified again before extraction. Selection is restricted to existing cached pure-train shards and this limitation must accompany the final result.\n\n'
    'Evidence: `'+str(OUT/'audit.json')+'`; combined immutable manifest `'+str(OUT/'combined-manifest.json')+'`; new-only manifest `'+str(OUT/'new-sources.json')+'`. No model, metric or GPU call has occurred for the extension. Prepare unique new owners; reuse all original forty-source seals, and run the combined analysis only after complete-support integrity checks. Do not enlarge the separate M1 or FGD cohorts.\n')
progress('RESULT R/registered extension frozen: original 40 preserved + 60 disjoint train sources; cached shards only, no new HF/Mac audio, no metric/model/GPU calls. Evidence='+str(OUT/'audit.json'))
checkpoint('v21 freeze single registered Phase R extension from existing caches',
    'Verify original cache mounts and prepare unique extension materialization owners, preserving baseline collectors and all FGD gates.',[OUT,doc])
print(json.dumps(summary),flush=True)
