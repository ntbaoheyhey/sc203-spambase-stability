"""Prepare a private CPU transfer of original sealed metadata, without scoring."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0]=['scripts/v21','scripts/v20','scripts/v16']
from phase_r_step import reenter,progress,checkpoint,read,sha,utc
from pack_job import BASE,pack
from remote_v20c import Session

reenter()
root=BASE.parent/'v21/codec-metadata-archive-v1'
dest=root/'preparation'
assert not dest.exists() and not (BASE/'codec-metadata-export').exists()
sources=sorted((root/'sources').glob('*/receipt.json'))
assert len(sources)==3
jobs=[]
for source in sources:
    assert subprocess.check_output(['git','show','HEAD:'+str(source)])==source.read_bytes()
    job=read(source)
    assert job['status']=='PINNED_ORIGINAL_METADATA_INVENTORY' and job['private']
    assert job['metric_calls']==job['gpu_hours']==0 and job['selection'] is False
    assert sha(job['original_result']['path'])==job['original_result']['sha256']
    assert not (BASE/job['name']/'metadata-collection.json').exists()
    jobs.append(dict(job,source_receipt=dict(path=str(source),sha256=sha(source))))
progress('PRE-STEP R/metadata transport alternative: authority=Phase R original collection and AUTHORIZATION.md fix-3; duplicate check=three original terminal uncollected owners, no active collector, no replacement scientific job; account=aajayagh, CPU/GPU=0. Original codec part2 serial collection took over an hour for 10673 metadata files; export exact metadata only to avoid serial storage-request overhead while preserving all seals.')
dest.mkdir()
os.environ['KAGGLE_CONFIG_DIR']=str(Path.home()/'.config/sc203')
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
session=None
verified=[]
try:
    session=Session('aajayagh',dest/'identity-transport',{'GetKernel','GetKernelSessionStatus'},read_only_account_lock=True)
    import hashlib
    for job in jobs:
        session.operation='v21_verify_original_archive_mount_identity'
        assert session.api.kernels_status(job['ref']).status.name=='COMPLETE'
        req=ApiGetKernelRequest();req.user_name,req.kernel_slug=job['ref'].split('/')
        with session.api.build_kaggle_client() as client:
            remote=client.kernels.kernels_api_client.get_kernel(req)
        assert remote.metadata.is_private and remote.metadata.current_version_number==job['version']
        assert hashlib.sha256(remote.blob.source.encode()).hexdigest()==job['script_sha256']
        verified.append(dict(ref=job['ref'],private=True,version=job['version'],script_sha256=job['script_sha256']))
finally:
    if session:session.close()
worker=Path('.qa/v21/scripts/codec_metadata_export_worker.py')
test=Path('.qa/v21/scripts/test_codec_metadata_export.py')
subprocess.run(['python3','-m','py_compile',str(worker),str(test)],check=True)
with (dest/'tests.log').open('x') as log:
    tested=subprocess.run(['python3',str(test)],stdout=log,stderr=subprocess.STDOUT)
assert tested.returncode==0
spec=dict(purpose='EXACT_ORIGINAL_METADATA_EXPORT',gpu=False,jobs=jobs,
    source_hashes={'codec_metadata_export_worker.py':sha(worker)},
    metric_calls=0,inference_calls=0,audio_files_copied=0,selection=False)
folder=pack('codec-metadata-export','aajayagh',{'codec_metadata_export_worker.py':str(worker)},
    'from codec_metadata_export_worker import main\nmain(bundle["spec"])',spec,
    timeout=1800,kernels=[job['ref'] for job in jobs])
for path in [worker,test,Path(__file__),Path('.qa/v21/scripts/pin_original_codec_metadata.py')]:
    shutil.copyfile(path,dest/path.name)
record=dict(utc=utc(),status='PREPARED_EXACT_ORIGINAL_METADATA_EXPORT',folder=str(folder),
    verified_original_sources=verified,files=sum(len(job['files']) for job in jobs),
    spec_sha256=sha(folder/'spec.json'),tests=6,test_log_sha256=sha(dest/'tests.log'),
    operational_deviation='Private CPU metadata archive replaces per-file transfer for three uncollected terminal codec owners. Original source versions, byte hashes and all metric ownership remain unchanged; no audio downloaded.',
    new_jobs=0,metric_calls=0,gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
with Path('docs/v21/RECONCILE_v21c.md').open('a') as stream:
    stream.write('\n## '+utc()+' — exact metadata transfer alternative\n\n'
        'The three remaining terminal run1400 codec owners are bound by original private kernel version, source hash, '
        'terminal metadata listing and original result bytes. A new private CPU bundle copies only those metadata '
        'files into archives with SHA256/size per member. No metric/model call or audio copy is implemented. '
        'Local import must verify archive and every member, refuse changed existing bytes, and preserve the original '
        'job identity in its collection receipt. The original part2 collection and collector13589 remain untouched. '
        'Six synthetic transfer-integrity tests pass. Evidence: `'+str(dest/'receipt.json')+'`.\n')
progress('RESULT R/metadata export prepared: exact original listing/version/hash pins and six synthetic tests PASS; zero metrics/GPU. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 prepare exact original codec metadata archive',
    'Submit this sole private CPU transfer job; collect its archives and import only hash-matching original metadata without overwriting evidence or recomputing metrics.',
    [dest,folder,'docs/v21/RECONCILE_v21c.md'])
print(json.dumps(dict(folder=str(folder),files=record['files'],status=record['status'])),flush=True)
