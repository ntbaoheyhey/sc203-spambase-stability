"""Certify the already-downloaded original result with exact manifest overlap."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

reenter()
base = Path('outputs/v16_20261108T162135Z')
folder = base/'v20b/binary-evidence-v22'
observed = base/'v22/binary-evidence-collections/2026-11-11T103052.315416+0000'
dest = base/'v22/binary-summary-reconciliation-v1'
assert not dest.exists() and not (folder/'summary-collection.json').exists()
progress('PRE-STEP v22/local binary-summary reconciliation: authority=fix-1 and v22 5e; duplicate check=original COMPLETE kernel and two already-downloaded summaries, no live collector or new network; account=none/GPU=0. Default output pagination succeeded. The local collector incorrectly assumed disjoint archives; require exact committed overlap, identical member hashes, and observed create/reuse counts before certifying. No job, download, model or metric.')
inputs = read(folder/'inputs.json')
value = read(folder/'collected-summary/binary-evidence-bootstrap/result.json')
assert read(observed/'status.json')['status'] == 'COMPLETE'
assert value['status'] == 'PASS_PINNED_BINARY_EVIDENCE'
assert value['account'] == inputs['account'] and value['version'] == 1
assert value['source_hashes'] == inputs['source_hashes'] and value['files'] == inputs['files']
assert value['metric_calls'] == value['audio_files'] == value['model_calls'] == value['gpu_hours'] == 0
assert value['tests'] == 6
testlog = (folder/'collected-summary/binary-evidence-bootstrap/tests.log').read_text()
assert 'Ran 6 tests' in testlog and testlog.rstrip().endswith('OK')
pins = {p['name']: p for p in inputs['files']}
seen, overlaps = {}, {}
for label, listing_name, archive_name in (
    ('baseline', 'baseline-members.json', 'baseline-original-metadata.bin'),
    ('f0', 'f0-members.json', 'f0-gate-evidence.bin')):
    pin = pins[listing_name]
    path = Path(pin['source'])
    assert subprocess.check_output(['git','show','HEAD:'+str(path)]) == path.read_bytes()
    assert sha(path) == pin['sha256'] and path.stat().st_size == pin['bytes']
    rows = read(path)['files']
    members = {r['path']: r for r in rows}
    assert len(members) == len(rows) == inputs['expected_files'][label]
    overlap = set(members) & set(seen)
    for name in overlap:
        assert members[name] == seen[name], 'Conflicting shared evidence'
        assert sha(name) == members[name]['sha256']
    first, second = value['first'][label], value['second'][label]
    assert first['files'] == second['files'] == len(members)
    assert first['created'] == len(members)-len(overlap) and first['reused'] == len(overlap)
    assert second['created'] == 0 and second['reused'] == len(members)
    for row in (first, second):
        assert row['archive_sha256'] == pins[archive_name]['sha256']
        assert row['members_sha256'] == pin['sha256']
    overlaps[label] = [members[name] for name in sorted(overlap)]
    seen.update(members)
original = read(folder/'submission.json')
files = [dict(path=str(p), sha256=sha(p), bytes=p.stat().st_size)
         for p in sorted((folder/'collected-summary').rglob('*')) if p.is_file()]
assert len(files) == 2
receipt = dict(utc=utc(), status='COMPLETE', files=files, metadata_only='selected verifier summaries',
    original_ref=read(folder/'spec.json')['ref'], original_kernel_id=original['kernel_id'], original_version=1,
    full_output_inventory_collected=False, original_metadata_files_recollected=0,
    metric_calls=0, new_jobs=0, gpu_hours=0, exact_manifest_overlap=overlaps)
dest.mkdir()
shutil.copyfile(__file__, dest/Path(__file__).name)
with (folder/'summary-collection.json').open('x') as stream:
    json.dump(receipt,stream,indent=2); stream.write('\n')
record = dict(utc=utc(), status='PASS_ORIGINAL_MOUNTED_METADATA_CERTIFIED',
    membership_checks=sum(inputs['expected_files'].values()), unique_files=len(seen),
    overlapping_members=overlaps, original_result=files[0], collection_sha256=sha(folder/'summary-collection.json'),
    diagnosis='Default pagination resolved HTTP400; shared identical manifest legitimately reused by F0 restore.',
    new_jobs=0, downloads=0, metric_calls=0, gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
with Path('docs/v22/PARETO_PROTOCOL.md').open('a') as stream:
    stream.write('\n## '+utc()+' — original binary metadata certified\n\nThe original private CPU verifier passed all 33,124 membership checks over 33,123 unique files and six transport tests in 62.257 seconds. One identical manifest belongs to both archives, so its reuse is required. A local collector assumption was corrected using the committed member inventories; original bytes and reports were unchanged. Evidence: `'+str(dest/'receipt.json')+'`. Owner-local transport is verified; no scoring or second kernel was launched.\n')
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## '+utc()+' — binary verifier collection resolved\n\n- Item: original COMPLETE verifier is certified, no remote job failure.\n- Evidence: `'+str(dest/'receipt.json')+'`.\n- Attempts: rejected page_size=1000 read, successful server-default read; local validation repaired for exactly one hash-identical overlapping file. Both downloaded reports were reused.\n- Next alternative: use certified owner-local binary transport for the first train cache and blend owner.\n- User decision: none; no integrity requirement changed.\n')
progress('RESULT v22/original binary metadata certified: 33124 membership checks/33123 unique files, six tests PASS; original COMPLETE job retained; collector-only errors resolved from exact manifests. Evidence='+str(dest/'receipt.json'))
checkpoint('v22 certify original binary metadata without recollection',
    'Submit the prepared unique partition-21 CPU train-audio owner once; bind binary transport to the first unique blend owner.',
    [dest, folder/'summary-collection.json', folder/'collected-summary', 'docs/v22/PARETO_PROTOCOL.md','docs/v21/BLOCKED.md'])
print(json.dumps(record),flush=True)
