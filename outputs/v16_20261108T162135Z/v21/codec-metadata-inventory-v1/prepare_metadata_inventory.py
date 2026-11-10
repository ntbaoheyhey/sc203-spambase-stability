"""Park failed archive transport and prepare its non-scientific inventory diagnosis."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from pack_job import pack, BASE

reenter()
original = BASE/'codec-metadata-export'
receipt = original/'metadata-collection.json'
assert read(original/'latest-status.json')['status'] == read(receipt)['status'] == 'ERROR'
for pin in read(receipt)['files']:
    assert sha(pin['path']) == pin['sha256']
failure = original/'collected/codec-metadata-export/failure.json'
log = original/'collected/kernel.redacted.log'
assert read(failure)['completed_jobs'] == 0 and read(failure)['metric_calls'] == 0
assert 'Mounted metadata inventory differs from original terminal listing' in log.read_text()
dest = BASE.parent/'v21/codec-metadata-inventory-v1'
assert not dest.exists() and not (BASE/'codec-metadata-inventory').exists()
progress('PRE-STEP R/diagnose failed metadata transfer: authority=AUTHORIZATION.md fix-3; duplicate check=terminal original export ERROR, zero completed archives, source metric jobs remain COMPLETE; account=aajayagh, CPU/GPU=0. Read the original log before action; no integrity check or source pin is relaxed.')
dest.mkdir()
inputs = read(original/'inputs.json')
for job in inputs['jobs']:
    assert sha(job['source_receipt']['path']) == job['source_receipt']['sha256']
    assert not (BASE/job['name']/'metadata-collection.json').exists()
worker = Path('.qa/v21/scripts/codec_metadata_inventory.py')
subprocess.run(['python3', '-m', 'py_compile', str(worker)], check=True)
with (dest/'synthetic-check.log').open('x') as stream:
    subprocess.run(['python3', str(worker)], stdout=stream, stderr=subprocess.STDOUT, check=True)
spec = dict(purpose='DIAGNOSE_METADATA_MOUNT_INVENTORY_ONLY', gpu=False, jobs=inputs['jobs'],
    source_hashes={worker.name: sha(worker)}, metric_calls=0, model_calls=0, audio_files_copied=0)
folder = pack('codec-metadata-inventory', 'aajayagh', {worker.name: str(worker)},
    'from codec_metadata_inventory import main\nmain(bundle["spec"])', spec,
    timeout=1800, kernels=read(original/'spec.json')['kernels'])
for source in [worker, Path(__file__)]: shutil.copyfile(source, dest/source.name)
record = dict(utc=utc(), status='PARKED_FAILED_EXPORT_DIAGNOSTIC_PREPARED',
    diagnosis='Exact mounted-vs-terminal metadata names differ; first failure before any completed archive. Missing/extra members are not logged by the original worker, so the cause remains unresolved.',
    evidence={str(p):sha(p) for p in [receipt, failure, log]}, folder=str(folder),
    original_sources_unchanged=True, metric_calls=0, gpu_hours=0, new_jobs=0)
(dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## '+record['utc']+' — codec metadata archive parked\n\n- Item: the first private metadata export failed the exact mounted inventory check before completing any archive.\n- Evidence: `'+str(dest/'receipt.json')+'`; original failure/log/collection hashes retained.\n- Attempts: one metadata-only CPU export, zero scientific reruns and zero completed archives.\n- Next alternative: one metadata-only CPU inventory diagnosis records missing/extra filenames from the original mounts. Preserve the mismatch guard; choose a verified transport alternative only after diagnosis. Independent legacy dev2 collection and all original ablation/baseline owners continue.\n- User decision: none for this authorized read-only diagnosis; no integrity waiver or new scoring is requested.\n')
progress('RESULT R/metadata export parked: diagnosed original inventory mismatch with missing/extra cause still unknown; immutable diagnostic prepared, no scientific rerun. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 park metadata export and prepare inventory diagnosis',
    'Submit the unique metadata-only CPU diagnosis once, reconcile legacy original receipt lineage, and continue Phase R/baseline monitoring.',
    [dest, folder, 'docs/v21/BLOCKED.md'])
print(json.dumps(dict(folder=str(folder), status=record['status'])), flush=True)
