"""Verify original cache output and prepare five private recipient dry-runs."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from pack_job import BASE, pack

reenter()
root = BASE.parent/'v21'
dest = root/'cache-bootstrap-preparation-v1'
assert not dest.exists()
owner = BASE/'metric-cache-export'
receipt = owner/'metadata-collection.json'
result_path = owner/'collected/sc203-private-cache/result.json'
assert read(owner/'latest-status.json')['status'] == 'COMPLETE'
for pin in read(receipt)['files']:
    assert sha(pin['path']) == pin['sha256']
for path in [receipt, result_path]:
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == path.read_bytes()
result = read(result_path)
assert result['status'] == 'VERIFIED_PRIVATE_CACHE_EXPORT'
assert result['files'] == read(owner/'inputs.json')['files']
assert result['metric_calls'] == result['model_calls'] == result['audio_files'] == result['gpu_hours'] == 0
source = read(owner/'submission.json')['ref'].removeprefix('/code/')
pilot = BASE/'baseline-score-dev-pilot'
pilot_result = pilot/'collected/fgd-baseline-scored/result.json'
for pin in read(pilot/'metadata-collection.json')['files']:
    assert sha(pin['path']) == pin['sha256']
pilot_data = read(pilot_result)
assert pilot_data['status'] == 'COMPLETE_FIXED_TRAIN_DEV_BASELINES'
assert pilot_data['sources'] == 1 and pilot_data['samples'] == 7
audit_path = pilot_result.parent/'metric-audit.json'
assert sha(audit_path) == pilot_data['metric_audit_sha256']
audit = read(audit_path)
assert audit['status'] == 'PASS' and audit['pending_intents'] == audit['changed_imported_results'] == 0
progress('PRE-STEP 5e/cache recipient bootstrap preparation: authority=AUTHORIZATION.md fix-3 and six-account private-sharing scope; duplicate check=single original private cache-export receipt and retained baseline pilot seals; account=none/GPU=0. Prepare only runtime/model-cache dry-runs; no scientific metrics, audio or model inference.')
dest.mkdir()
files = {'kaggle_runtime.py':'scripts/v20/kaggle_runtime.py',
         'offline_bootstrap_worker.py':'.qa/v21/scripts/offline_bootstrap_worker.py',
         'stage_metric_cache.py':'.qa/v21/scripts/stage_metric_cache.py',
         'wheels-expected.json':str(root/'offline-wheels-v1/expected.json'),
         'metric-cache-manifest.json':str(root/'metric-cache-v1/manifest.json')}
pilot_inputs = read(pilot/'inputs.json')
jobs = []
for short, account in [('aaj','aajayagh'),('lq','lquangnhtt'),('mnh','mnhcutephoomaique'),('tiet','tietietie'),('vien','vientaifjs')]:
    offline = dict(pilot_inputs['offline_bootstrap'], account=account)
    spec = dict(account=account,offline_bootstrap=offline,
        metric_pins=pilot_inputs['metric_pins'],
        metric_cache_manifest_sha256=pilot_inputs['metric_cache_manifest_sha256'],
        expected_cache_output=dict(path=str(result_path),sha256=sha(result_path)),
        source_hashes={name:sha(path) for name,path in files.items()},
        training=False,metric_calls=0,model_calls=0,audio_downloads=0)
    entry = 'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom stage_metric_cache import main as stage_cache\nstage_cache(bundle["spec"])'
    folder = pack('bootstrap-cache-'+short,account,files,entry,spec,timeout=3600,kernels=[source])
    jobs.append(dict(account=account,folder=str(folder),source_refs=[source],spec_sha256=sha(folder/'spec.json'),datasets=[]))
plan = dict(utc=utc(),status='PREPARED_PRIVATE_CACHE_RECIPIENT_DRY_RUNS',jobs=jobs,
    owner_receipt=dict(path=str(receipt),sha256=sha(receipt)),metric_calls=0,gpu_hours=0)
(dest/'distribution.json').write_text(json.dumps(plan,indent=2)+'\n')
summary = dict(utc=utc(),status='VERIFIED_EXPORT_AND_RETAINED_PILOT',
    cache_result=dict(path=str(result_path),sha256=sha(result_path)),
    cache_total_bytes=result['total_bytes'],pilot_result=dict(path=str(pilot_result),sha256=sha(pilot_result)),
    pilot_sources=pilot_data['sources'],pilot_samples=pilot_data['samples'],
    pilot_wall_s=pilot_data['wall_s'],pilot_metric_audit=dict(path=str(audit_path),sha256=sha(audit_path)),
    pilot_sealed_requests=audit['sealed_requests'],
    plan_sha256=sha(dest/'distribution.json'),new_jobs=0,new_metric_calls=0,gpu_hours=0,
    baseline_partition_plan='At most eight whole sources per job, 2x measured pilot source time plus 900s, below a nine-hour CPU limit; pilot source excluded, scores never read for selection')
(dest/'receipt.json').write_text(json.dumps(summary,indent=2)+'\n')
shutil.copyfile(__file__,dest/'prepare_cache_bootstraps.py')
shutil.copyfile('.qa/v21/scripts/plan_input_access.py',dest/'plan_input_access.py')
with Path('docs/v21/BASELINES_TRAIN_DEV.md').open('a') as stream:
    stream.write('\n## '+utc()+' — original baseline score pilot sealed\n\n'
        'The original one-source/seven-variant pilot is COMPLETE, collected once, and its '+str(audit['sealed_requests'])+' sealed requests pass the integrity audit. '
        'Measured worker time is '+format(pilot_data['wall_s'],'.3f')+' seconds; this is used only for session partitioning. '
        'No partial quality statistics or method choice is made. The source remains the sole original owner in final support. '
        'The three-file private cache export matches all original pins; five recipient runtime/cache dry-runs are prepared before remaining baseline launches. '
        'Evidence: `'+str(dest/'receipt.json')+'`.\n')
with Path('docs/v21/KAGGLE_SHARING.md').open('a') as stream:
    stream.write('\n## '+utc()+' — private output cache verified\n\n'
        'The unique private CPU export completed and verified '+str(result['total_bytes'])+' bytes against the original three model/wheel pins, without metrics, audio or model inference. '
        'Evidence: `'+str(result_path)+'`. Recipient grants/readback and mounted-byte/runtime dry-runs remain required; successful owner execution does not establish recipient access.\n')
progress('RESULT 5e/cache and pilot verification PASS; five runtime-only recipient bundles prepared. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 verify cache export and prepare recipient dry-runs',
    'Grant only the five allowed cache recipients, verify original private input access, then submit each unique runtime-only dry-run once; keep Phase R collectors intact.',
    [dest,*[job['folder'] for job in jobs],'docs/v21/BASELINES_TRAIN_DEV.md','docs/v21/KAGGLE_SHARING.md'])
print(json.dumps(summary),flush=True)
