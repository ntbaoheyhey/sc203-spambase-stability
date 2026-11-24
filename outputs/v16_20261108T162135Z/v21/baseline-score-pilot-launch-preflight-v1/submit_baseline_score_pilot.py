"""Check all original pins before the first CPU baseline metric submission."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, read, sha, utc, main

docs = reenter()
root = Path('outputs/v16_20261108T162135Z/v21')
plan = root/'baseline-score-pilot-v1/distribution.json'
job, = read(plan)['jobs']
folder = Path(job['folder'])
spec, inputs = read(folder/'spec.json'), read(folder/'inputs.json')
assert spec['account'] == job['account'] == 'sirvesta128' and not spec['gpu']
assert not (folder/'submission-intent.json').exists() and not (folder/'submission.json').exists()
assert not (folder/'submission-result.json').exists()
assert inputs['descriptive_only'] and not inputs['selection'] and not inputs['training'] and not inputs['fresh_test']
assert len(inputs['rows']) == 7 and len({r['source_id'] for r in inputs['rows']}) == 1
assert all(r['official_split'] == 'train' and r['role'] == 'fgd-dev' for r in inputs['rows'])
for path in [plan, folder/'spec.json', folder/'inputs.json', Path(spec['script'])]:
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == path.read_bytes()
access = [read(path) for path in (root/'recipient-verification').glob('*/result.json')]
access = [r for r in access if r.get('account') == spec['account'] and r.get('plan', {}).get('sha256') == sha(plan)
          and r.get('status') == 'RECIPIENT_METADATA_LISTINGS_AND_LOCAL_PINS_VERIFIED']
assert len(access) == 1
assert set(spec['kernels']) == {item['ref'] for item in access[0]['inputs']}
for item in access[0]['inputs']:
    assert sha(item['receipt']['path']) == item['receipt']['sha256']
assert read(root/'metric-cache-v1/verified.json')['status'] == 'VERIFIED_PRIVATE_CACHE_METADATA'
assert read(root/'offline-wheels-v1/verified-private.json')['status'] == 'VERIFIED_PRIVATE'
assert read(root.parent/'v20b/bootstrap-sir-offline/collected/offline-bootstrap/result.json')['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
assert set(spec['datasets']) == {read(root/'metric-cache-v1/manifest.json')['dataset'], read(root/'offline-wheels-v1/verified-private.json')['dataset']}
progress('PRE-STEP 5e/baseline score launch binding: authority=AUTHORIZATION.md fix-3 train-dev baselines; duplicate check=unique retained seven-clip source, no prior score owner/intent, original hashes and recipient verification; account=sirvesta128 CPU/GPU=0. Verified offline runtime and private cache preserve every metric pin; no FGD training or selection.')
dest = root/'baseline-score-pilot-launch-preflight-v1'
dest.mkdir(exist_ok=False)
shutil.copyfile(__file__, dest/'submit_baseline_score_pilot.py')
(dest/'result.json').write_text(json.dumps(dict(utc=utc(), status='PASS_UNIQUE_CPU_SCORE_PREFLIGHT', reentry_documents=docs,
    spec_sha256=sha(folder/'spec.json'), access=access[0], metric_calls=0, gpu_hours=0), indent=2)+'\n')
checkpoint('v21 verify unique train-dev metric pilot launch bindings',
    'Submit the immutable CPU baseline score pilot once; continue original Phase R and generation monitoring.', [dest])
sys.argv = [sys.argv[0], 'submit', str(folder), '--next',
    'Monitor the original baseline score pilot; retain its source owner, collect only terminal original jobs, and keep FGD training gated.']
main()
