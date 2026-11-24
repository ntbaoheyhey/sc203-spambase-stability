"""Bind a diagnosed metadata-only transport recovery, preserving source jobs."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from pack_job import BASE, pack

docs = reenter()
original = BASE/'codec-metadata-export'
diagnostic = BASE/'codec-metadata-inventory'
result_path = diagnostic/'collected/codec-metadata-inventory/result.json'
dest = BASE.parent/'v21/codec-metadata-archive-v2/preparation'
assert not dest.exists() and not (BASE/'codec-metadata-export-v2').exists()
for folder in [original, diagnostic]:
    receipt = folder/'metadata-collection.json'
    assert subprocess.check_output(['git','show','HEAD:'+str(receipt)]) == receipt.read_bytes()
    for pin in read(receipt)['files']:
        assert sha(pin['path']) == pin['sha256']
assert read(original/'latest-status.json')['status'] == 'ERROR'
assert read(diagnostic/'latest-status.json')['status'] == 'COMPLETE'
assert 'Mounted metadata inventory differs from original terminal listing' in (original/'collected/kernel.redacted.log').read_text()
diagnosis = read(result_path)
assert diagnosis['status'] == 'METADATA_INVENTORY_DIAGNOSED'
assert diagnosis['metric_calls'] == diagnosis['model_calls'] == diagnosis['gpu_hours'] == 0
jobs = read(original/'inputs.json')['jobs']
by_name = {row['name']:row for row in diagnosis['jobs']}
assert set(by_name) == {row['name'] for row in jobs}
commands = subprocess.check_output(['ps','-axo','command'],text=True).splitlines()
for job in jobs:
    row = by_name[job['name']]
    assert row['missing'] == [] and row['extra'] == ['__output__.json']
    assert row['original_ref'] == job['ref'] and row['original_kernel_id'] == job['kernel_id']
    assert row['original_version'] == job['version']
    assert row['original_result_sha256'] == job['original_result']['sha256']
    assert row['expected_files'] == len(job['files']) and row['mounted_files'] == len(job['files'])+1
    assert sha(job['source_receipt']['path']) == job['source_receipt']['sha256']
    assert not (BASE/job['name']/'metadata-collection.json').exists()
    assert not any('collect-json' in line and str(BASE/job['name']) in line and ' -lc ' not in line for line in commands)
    job['diagnosed_mount_extras'] = row['extra']
    job['inventory_diagnosis'] = dict(path=str(result_path), sha256=sha(result_path))
progress('PRE-STEP R/metadata transport recovery v2: authority=AUTHORIZATION.md fix-3; duplicate check=original export ERROR with zero completed archives, all original metric owners COMPLETE, no active owner collector or receipt; account=aajayagh CPU/GPU=0. Diagnosis: only mount-added __output__.json differs on all three owners; every original terminal member is present. Preserve auxiliary bytes/hash separately and export the exact original inventory.')
dest.mkdir(parents=True)
worker = Path('.qa/v21/scripts/codec_metadata_export_worker_v2.py')
test = Path('.qa/v21/scripts/test_codec_metadata_export_v2.py')
subprocess.run(['python3','-m','py_compile',str(worker),str(test)],check=True)
with (dest/'tests.log').open('x') as stream:
    subprocess.run(['python3',str(test)],stdout=stream,stderr=subprocess.STDOUT,check=True)
spec = dict(purpose='EXACT_ORIGINAL_METADATA_EXPORT',gpu=False,jobs=jobs,
    source_hashes={worker.name:sha(worker)},inventory_diagnosis=dict(path=str(result_path),sha256=sha(result_path)),
    recovery_of=dict(folder=str(original),spec_sha256=sha(original/'spec.json')),
    metric_calls=0,inference_calls=0,audio_files_copied=0,selection=False)
folder = pack('codec-metadata-export-v2','aajayagh',{worker.name:str(worker)},
    'from codec_metadata_export_worker_v2 import main\nmain(bundle["spec"])',spec,
    timeout=1800,kernels=read(original/'spec.json')['kernels'])
record = dict(utc=utc(),status='PREPARED_DIAGNOSED_METADATA_TRANSPORT_RECOVERY',documents=docs,
    diagnosis='All original metadata members are present; each Kaggle mount adds only __output__.json. Its hash/size will be recorded separately without copying it as an original result. Missing or any other extra file still refuses export.',
    evidence={str(p):sha(p) for p in [original/'metadata-collection.json',original/'collected/kernel.redacted.log',diagnostic/'metadata-collection.json',result_path]},
    folder=str(folder),tests=11,test_log_sha256=sha(dest/'tests.log'),
    source_jobs_unchanged=True,metric_calls=0,gpu_hours=0,audio_files=0,new_jobs=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
for source in [worker,test,Path(__file__),Path('.qa/v21/scripts/test_codec_metadata_export.py')]:
    shutil.copyfile(source,dest/source.name)
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## '+record['utc']+' — metadata transport diagnosis and bounded recovery\n\n- Item: original codec metadata archive inventory mismatch.\n- Evidence: `'+str(dest/'receipt.json')+'`; diagnostic original names, result hashes and all collection pins match.\n- Attempts: one failed transport, one successful read-only inventory diagnosis; no scientific metric rerun.\n- Next alternative: one immutable private CPU transport recovery accepts only the observed mount-added `__output__.json`, records its hash separately, and preserves the full original inventory and every original metric seal. Eleven integrity tests pass.\n- User decision: none for this authorized transport recovery; no missing/changed original file is accepted.\n')
progress('RESULT R/metadata recovery prepared: exact source/diagnostic bindings and eleven integrity tests PASS; original jobs untouched; evidence='+str(dest/'receipt.json'))
checkpoint('v21 diagnose mount auxiliary and prepare metadata transport recovery',
    'Submit codec-metadata-export-v2 once, then verify/import original archives; keep original Phase R and train-dev owners running.',
    [dest,folder,'docs/v21/BLOCKED.md'])
print(json.dumps(dict(folder=str(folder),files=sum(len(j['files']) for j in jobs),tests=11)),flush=True)
