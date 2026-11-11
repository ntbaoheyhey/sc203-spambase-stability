"""Submit exactly the diagnosed pre-metric no-CUDA recovery after every guard."""
import json
import os
from pathlib import Path
import subprocess
import sys
sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, read, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z/v20b')
root = base.parent/'v22/extension-render-3-private-recovery-v2'
plan = root/'plan.json'
job, = read(plan)['jobs']
folder = Path(job['folder'])
spec, inputs = read(folder/'spec.json'), read(folder/'inputs.json')
assert spec['gpu'] and inputs['mode'] == 'gpu' and inputs['training'] is False
assert inputs['metric_calls'] == 0 and inputs['model_downloads_allowed'] is False
assert spec['account'] == job['account'] == 'mnhcutephoomaique'
diagnosis = job['failed_original']
assert sha(diagnosis['path']) == diagnosis['sha256']
record = read(diagnosis['path'])
assert record['status'] == 'DIAGNOSED_PRE_METRIC_INFRASTRUCTURE_NO_CUDA'
assert all(sha(p['path']) == p['sha256'] for p in record['original_evidence'])
original = Path(record['original_folder'])
assert read(original/'latest-status.json')['status'] == 'ERROR'
assert read(original/'collected/generated/result.json')['completed'] == 0
assert not (folder/'submission-intent.json').exists() and not (folder/'submission.json').exists()
assert not any(r['ref'] == spec['ref'] for r in read(base/'kaggle-runs.json')['runs'])
for path in [plan, folder/'spec.json', folder/'inputs.json', Path(spec['script']), Path(diagnosis['path'])]:
    assert subprocess.check_output(['git','show','HEAD:'+str(path)]) == path.read_bytes(), path
assert sha(spec['script']) == spec['script_sha256'] and sha(folder/'spec.json') == job['spec_sha256']
mapping = read(job['asset_mapping'])
assert mapping['status'] == 'verified_private' and mapping['account'] == spec['account']
assert mapping['plan_sha256'] == sha(plan) and mapping['spec_sha256'] == sha(folder/'spec.json')
assert set(mapping['dataset_sources']) == set(spec['datasets'])
assert all(sha(p['path']) == p['sha256'] for p in mapping['receipts'])
assert not spec['kernels'] and not job['source_refs']
assert subprocess.check_output(['git','show','HEAD:'+str(Path(job['asset_mapping']))]) == Path(job['asset_mapping']).read_bytes()
verification, = [read(pin['path']) for pin in mapping['receipts']]
assert verification['status'] == 'RECIPIENT_PRIVATE_EXTENSION_DATASETS_VERIFIED'
assert verification['local_model_and_audio_hashes_verified']
assert set(spec['datasets']) == {r['ref'] for r in verification['datasets']}
assert all(r['private'] for r in verification['datasets'])
prior_plan = read(read(plan)['prior_unsubmitted_plan']['path'])
prior_job, = prior_plan['jobs']
assert not (Path(prior_job['folder'])/'submission-intent.json').exists()
assert not (Path(prior_job['folder'])/'submission.json').exists()
assert read(plan)['new_payload_sha256'] == read(plan)['unchanged_payload_sha256'] == spec['payload_sha256']
assert inputs['worker_timeout_s'] == sum(inputs['stage_bounds_seconds'].values())+300
assert spec['timeout_s'] == inputs['worker_timeout_s']+600 < 10800
progress('PRE-STEP v22/R first diagnosed CUDA recovery: authority=single v22 entry sections 1/5c/5e; duplicate check=committed original ERROR with zero completed clips/metrics, no new intent or registry identity, original codec owner preserved; account='+spec['account']+'; fresh real quota/reservation/session feasibility checked inside submit_gpu before sole SaveKernel. Remedy=prior-successful GPU account with verified private assets and pinned offline bootstrap.')
dest = root/('submit-'+utc().replace(':',''))
dest.mkdir(exist_ok=False)
(dest/'v22_submit_render_private_recovery.py').write_text(Path(__file__).read_text())
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home()/'.config/sc203'))
with (dest/'command.log').open('x') as stream:
    run = subprocess.run(['.qa/v15-remote/bin/python','scripts/v20/submit_gpu.py',str(folder)],env=env,stdout=stream,stderr=subprocess.STDOUT)
(dest/'command.redacted.log').write_text((dest/'command.log').read_text().replace(str(Path.home()),'<HOME>'))
saved = read(folder/'submission-result.json') if (folder/'submission-result.json').exists() else {}
result = dict(utc=utc(), status=saved.get('status','LOCAL_PREFLIGHT_REQUIRES_RECONCILIATION'), returncode=run.returncode,
    reentry_documents=docs, folder=str(folder), account=spec['account'], diagnosis=diagnosis, scientific_retry=False, infrastructure_recovery=1, automatic_retry=False)
(dest/'result.json').write_text(json.dumps(result,indent=2)+'\n')
paths = [dest/'result.json', dest/'command.redacted.log', dest/'v22_submit_render_private_recovery.py', folder, 'registry/v20-gpu-ledger.jsonl','registry/v20-runs.jsonl',base/'kaggle-runs.json']
if result['status'] != 'SUBMITTED_VERIFIED_PRIVATE_T4':
    with Path('docs/v21/BLOCKED.md').open('a') as stream:
        stream.write('\n## '+utc()+' — render-3 recovery submit parked\n\n- Item: '+result['status']+'.\n- Evidence: `'+str(dest/'result.json')+'`.\n- Attempts: one guarded call; no automatic retry.\n- Next alternative: reconcile identity/transport before any further action, continue independent scorers/research.\n- User decision: none for existing alternatives.\n')
    paths.append('docs/v21/BLOCKED.md')
progress('RESULT v22/R CUDA recovery submit: '+result['status']+'; evidence='+str(dest/'result.json'))
checkpoint('v22 submit diagnosed render-3 GPU recovery','Poll original extension owners and diagnosed recovery; finish complete-support scoring before F0; continue DFT/research preparation.',paths)
print(json.dumps(result),flush=True)
