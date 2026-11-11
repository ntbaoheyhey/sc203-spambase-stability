"""Package a single private CPU transfer of an original terminal owner."""
import argparse
import json
from pathlib import Path
import py_compile
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from pack_job import BASE, pack

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('name', choices=['ablation-score-1-'+str(i) for i in range(1,5)])
args = parser.parse_args()
docs = reenter()
root = BASE.parent/'v21/ablation-metadata-archive-v1'
tools_receipt = root/'tool-preparation/receipt.json'
assert subprocess.check_output(['git','show','HEAD:'+str(tools_receipt)]) == tools_receipt.read_bytes()
tools = read(tools_receipt)
for name, digest in tools['source_hashes'].items():
    assert sha(Path('.qa/v21/scripts')/name) == digest
source = root/'sources'/args.name/'receipt.json'
assert subprocess.check_output(['git','show','HEAD:'+str(source)]) == source.read_bytes()
job = read(source)
assert job['status'] == 'PINNED_ORIGINAL_METADATA_INVENTORY' and job['private']
assert job['name'] == args.name and job['audio_downloaded'] is False
assert job['metric_calls'] == job['new_jobs'] == job['gpu_hours'] == 0
owner = BASE/args.name
spec = read(owner/'spec.json')
assert job['account'] == spec['account'] and job['ref'] == spec['ref']
assert sha(job['original_result']['path']) == job['original_result']['sha256']
assert not (owner/'metadata-collection.json').exists()
commands = subprocess.check_output(['ps','-axo','command'], text=True).splitlines()
assert not any('collect-json' in line and str(owner) in line and ' -lc ' not in line for line in commands)
name = 'ablation-metadata-export-1-'+args.name.rsplit('-',1)[1]
assert not (BASE/name).exists()
progress('PRE-STEP R/prepare '+name+': authority=AUTHORIZATION.md fix-3 and Phase R collection; duplicate check=original terminal source/version/summary/inventory receipt, no owner collector or receipt and no transfer bundle; account='+spec['account']+', CPU/GPU=0. Same-owner private input only; exact original metadata, no metrics/models/audio.')
job['source_receipt'] = dict(path=str(source), sha256=sha(source))
job['diagnosed_mount_extras'] = ['__output__.json']
job['inventory_diagnosis'] = dict(path=str(tools_receipt), sha256=sha(tools_receipt),
    policy=tools['mount_auxiliary_policy'])
worker = Path('.qa/v21/scripts/ablation_metadata_worker.py')
payload = dict(purpose='EXACT_ORIGINAL_METADATA_EXPORT', gpu=False, jobs=[job],
    source_hashes={worker.name:sha(worker)}, metric_calls=0, inference_calls=0,
    audio_files_copied=0, selection=False)
folder = pack(name, spec['account'], {worker.name:str(worker)},
    'from ablation_metadata_worker import main\nmain(bundle["spec"])',
    payload, timeout=1800, kernels=[job['ref']])
local_run = Path('.qa/v21/scripts')/(name+'_bundle.py')
shutil.copyfile(folder/'run.py', local_run)
py_compile.compile(str(local_run), doraise=True)
dest = root/'preparations'/name
dest.mkdir(parents=True)
state_source = Path('scripts/v21/state_checkpoint.py')
state_text = state_source.read_text()
state_needle = "'metric-cache-export', 'codec-metadata-')"
if state_needle in state_text:
    candidate = Path('.qa/v21/scripts/state_checkpoint_ablation_transports.py')
    candidate.write_text(state_text.replace(state_needle, "'metric-cache-export', 'codec-metadata-', 'ablation-metadata-')"))
    py_compile.compile(str(candidate), doraise=True)
    shutil.copyfile(candidate, state_source)
    shutil.copyfile(candidate, dest/candidate.name)
poll_source = Path('.qa/v21/scripts/poll_active_bounded.py')
poll_text = poll_source.read_text()
poll_needle = "'codec-metadata-', 'bootstrap-')"
if poll_needle in poll_text:
    poll_source.write_text(poll_text.replace(poll_needle, "'codec-metadata-', 'bootstrap-', 'ablation-metadata-')"))
    py_compile.compile(str(poll_source), doraise=True)
    shutil.copyfile(poll_source, dest/poll_source.name)
shutil.copyfile(__file__, dest/Path(__file__).name)
(dest/'receipt.json').write_text(json.dumps(dict(utc=utc(), status='PREPARED_ORIGINAL_METADATA_ONLY',
    documents=docs, folder=str(folder), original_source=dict(path=str(source),sha256=sha(source)),
    bundle_spec_sha256=sha(folder/'spec.json'), source_jobs_unchanged=True,
    metric_calls=0,gpu_hours=0,audio_files=0), indent=2)+'\n')
progress('RESULT R/prepare '+name+': committed original source pins and unchanged seal transport; evidence='+str(dest/'receipt.json'))
checkpoint('v21 prepare '+name,
    'Submit the unique owner-local CPU metadata transfer once; preserve all original scientific jobs and collect its archive only after terminal verification.', [folder,dest,state_source])
print(json.dumps(dict(folder=str(folder),account=spec['account'],original_files=len(job['files']))),flush=True)
