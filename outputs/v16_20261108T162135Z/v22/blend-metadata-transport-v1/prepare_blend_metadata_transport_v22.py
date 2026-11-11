"""Bind the existing archive plus its inventory to the private upload."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

sys.path[:0] = ['.qa/v21/scripts','scripts/v21']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from stage_original_metadata_v22 import restore

SOURCE = Path('outputs/v16_20261108T162135Z/v22/blend-original-metadata-cache-v1')
DEST = SOURCE.parent/'blend-metadata-transport-v1'

reenter()
assert not DEST.exists()
original = read(SOURCE/'manifest.json')
assert subprocess.check_output(['git','show','HEAD:'+str(SOURCE/'manifest.json')]) == (SOURCE/'manifest.json').read_bytes()
progress('PRE-STEP v22/private metadata transport binding: authority=v22 V change 2 and authorized private SC203 asset provisioning; duplicate check=preserved committed archive and ten original collections, no upload intent or scientific blend owner; account=none/GPU=0. Bind original member inventory alongside unchanged archive, run local transport integrity checks, and prepare single private upload.')
DEST.mkdir(parents=True,exist_ok=False)
package = DEST/'package';package.mkdir()
for name in ('stage_original_metadata_v22.py','test_stage_original_metadata_v22.py'):
    shutil.copyfile(Path('.qa/v21/scripts')/name,package/name)
run = subprocess.run(['python3','test_stage_original_metadata_v22.py','-v'],cwd=package,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
(DEST/'tests.redacted.log').write_text(run.stdout.replace(str(Path.home()),'<HOME>'))
assert run.returncode == 0 and 'Ran 6 tests' in run.stdout and run.stdout.rstrip().endswith('OK')
target = Path('.qa/v21/blend-metadata-stage-verification-v22');assert not target.exists()
archive = original['files'][0]
listing = Path(original['members']['path'])
started = time.monotonic()
restored = restore(archive['source'],archive,listing,original['members'],target)
restored['wall_seconds'] = time.monotonic()-started
assert restored['files'] == restored['created'] == original['metadata_files'] and restored['reused']==0
files = [archive,dict(name='members.json',source=str(listing),bytes=listing.stat().st_size,sha256=sha(listing))]
manifest = dict(utc=utc(),status='VERIFIED_ORIGINAL_METADATA_PRIVATE_TRANSPORT',owner=original['owner'],dataset=original['dataset'],
    files=files,total_bytes=sum(p['bytes'] for p in files),original_archive_receipt=dict(path=str(SOURCE/'manifest.json'),sha256=sha(SOURCE/'manifest.json')),
    local_stage=restored,local_tests=6,source_hashes={p.name:sha(p) for p in package.iterdir() if p.is_file()},
    metric_calls=0,model_calls=0,audio_files=0,new_jobs=0,gpu_hours=0)
(DEST/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
for name in ('prepare_blend_metadata_transport_v22.py','blend_cache_operations_v22.py'):
    shutil.copyfile(Path('.qa/v21/scripts')/name,DEST/name)
with Path('docs/v22/PARETO_PROTOCOL.md').open('a') as stream:
    stream.write('\n## '+manifest['utc']+' — original metadata transport prepared\n\n'
        'All 33,096 metadata files from the ten original full-dev owners are bound to a byte-identical archive. Its inventory travels alongside it so every file can be verified before staging. The transport refuses traversal, symlinks, missing/extra/duplicate members, altered bytes and conflicting destinations; unchanged reuse preserves existing files. Six synthetic tests and one full original-metadata restore passed locally. No audio/model or scientific metric was used. Evidence: `'+str(DEST/'manifest.json')+'`. Upload remains private and requires verified recipient access before scoring.\n')
progress('RESULT v22/private metadata transport prepared: six tests and full byte-identical staging PASS; evidence='+str(DEST/'manifest.json')+'; zero scientific calls.')
checkpoint('v22 bind verified original metadata transport',
    'Upload the committed two-file metadata cache once under lquangnhtt; verify private metadata and recipient access. Collect original signed runtime and monitor original extension owners.',[DEST,'docs/v22/PARETO_PROTOCOL.md'])
print(json.dumps(dict(status=manifest['status'],total_bytes=manifest['total_bytes'],stage_seconds=restored['wall_seconds'])),flush=True)
