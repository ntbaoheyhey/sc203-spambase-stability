"""Bind one retained train-dev source to its first fixed baseline metric owner."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21','scripts/v20']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from pack_job import pack, BASE

reenter()
root = BASE.parent/'v21'
dest = root/'baseline-score-pilot-v1'
assert not dest.exists()
prep = root/'baseline-score-preparation-v1'
spec = read(prep/'template.json')
generated = BASE/'baseline-gen-dev-pilot'
audio = BASE/'fgd-audio-dev-pilot'
visqol = BASE/'visqol-setup-2-localefix'
gen_result = generated/'collected/fgd-baseline-generated/result.json'
audio_result = audio/'collected/fgd-audio/result.json'
gen = read(gen_result)
assert gen['status'] == 'COMPLETE_FIXED_BASELINE_GENERATION' and gen['samples'] == 7 and gen['sources'] == 1
assert gen['metric_calls'] == gen['training_steps'] == 0
assert read(generated/'latest-status.json')['status'] == 'COMPLETE'
for folder in [generated,audio]:
    collection = read(folder/'metadata-collection.json')
    assert all(sha(pin['path']) == pin['sha256'] for pin in collection['files'])
    result_path = gen_result if folder == generated else audio_result
    assert any(pin['path'] == str(result_path) and pin['sha256'] == sha(result_path) for pin in collection['files'])
    assert subprocess.check_output(['git','show','HEAD:'+str(result_path)]) == result_path.read_bytes()
build = read(visqol/'collected/visqol-build/result.json')
assert build['status'] == 'PASS' and spec['visqol'] == {k:build[k] for k in spec['visqol']}
cache = root/'metric-cache-v1'
assert read(cache/'verified.json')['status'] == 'VERIFIED_PRIVATE_CACHE_METADATA'
cache_manifest = read(cache/'manifest.json')
assert {p['sha256'] for p in spec['metric_pins']} == {p['sha256'] for p in cache_manifest['files']}
offline = BASE/'bootstrap-sir-offline'
assert read(offline/'collected/offline-bootstrap/result.json')['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
assert read(root/'offline-wheels-v1/verified-private.json')['status'] == 'VERIFIED_PRIVATE'
progress('PRE-STEP 5e/fixed baseline metric pilot preparation: authority=AUTHORIZATION.md fix-3 train-dev baseline queue; duplicate check=one original seven-clip train-dev generation owner with metric_calls=0 and no baseline scoring intent; account=sirvesta128 CPU/GPU=0. Use passing exact offline bootstrap and private mounted metric models, unchanged scoring worker/configuration. Pilot source remains owned once in final support; timing only informs later session partitioning.')
dest.mkdir()
files = {name:str(prep/name) for name in spec['source_hashes']}
assert {name:sha(path) for name,path in files.items()} == spec['source_hashes']
files.update({'stage_metric_cache.py':str(cache/'stage_metric_cache.py'),
              'metric-cache-manifest.json':str(cache/'manifest.json'),
              'offline_bootstrap_worker.py':'.qa/v21/scripts/offline_bootstrap_worker.py',
              'wheels-expected.json':str(root/'offline-wheels-v1/expected.json')})
rows = read(generated/'inputs.json')['rows']
assert len(rows) == 7 and len({r['source_id'] for r in rows}) == 1
assert all(r['role'] == 'fgd-dev' and r['official_split'] == 'train' for r in rows)
spec.update(status='BOUND_FIXED_TRAIN_DEV_BASELINE_PILOT',rows=rows,
    audio_results=[dict(path=str(audio_result),sha256=sha(audio_result))],
    generated_results=[dict(path=str(gen_result),sha256=sha(gen_result))],
    offline_bootstrap=read(offline/'inputs.json'),metric_cache_manifest_sha256=sha(cache/'manifest.json'),
    source_hashes={name:sha(path) for name,path in files.items()},
    purpose='First unique source-owned fixed M1/B1-0 scores; retained pilot for timing/integrity, not method selection')
refs = [read(folder/'submission.json')['ref'].removeprefix('/code/') for folder in [audio,generated,visqol]]
datasets = [cache_manifest['dataset'],read(root/'offline-wheels-v1/verified-private.json')['dataset']]
folder = pack('baseline-score-dev-pilot','sirvesta128',files,
    'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom stage_metric_cache import main as stage_cache\nstage_cache(bundle["spec"])\nfrom train_dev_baseline_score_worker import main\nmain(bundle["spec"])',
    spec,timeout=10800,datasets=datasets,kernels=refs)
plan = dict(utc=utc(),status='PREPARED_REQUIRES_PRIVATE_INPUT_ACCESS',jobs=[dict(account='sirvesta128',folder=str(folder),
    source_refs=refs,spec_sha256=sha(folder/'spec.json'),datasets=datasets,sources=1,samples=7,
    source_ids=sorted({r['source_id'] for r in rows}),source_ownership='Retained; excluded from all subsequent baseline score parts')],
    training=False,selection=False,descriptive_only=True,metric_calls=0)
(dest/'distribution.json').write_text(json.dumps(plan,indent=2)+'\n')
shutil.copyfile('.qa/v21/scripts/prepare_baseline_score_pilot.py',dest/'prepare_baseline_score_pilot.py')
result = dict(utc=utc(),status='PREPARED_FIRST_FIXED_BASELINE_METRIC_OWNER',plan_sha256=sha(dest/'distribution.json'),
    worker_sha256=sha(prep/'train_dev_baseline_score_worker.py'),generation_result_sha256=sha(gen_result),
    original_runtime_and_metric_sources_unchanged=True,source_count=1,samples=7,metric_calls=0,gpu_hours=0,
    feasibility='One source / 37 branch-reference metric sets, 3-hour CPU limit; remaining parts wait for measured complete pilot timing.')
(dest/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')
with Path('docs/v21/BASELINES_TRAIN_DEV.md').open('a') as stream:
    stream.write('\n## '+utc()+' — source-owned metric pilot prepared\n\n'
        'The original seven-clip generation pilot now binds a single CPU scoring owner on sirvesta128, using its successful offline bootstrap and exact private checkpoint cache. '
        'The fixed M1/B1-0 worker and all metric/runtime source bytes remain unchanged. The source stays in final 64-source support and is excluded from later owners. '
        'Private original-input access must pass before its sole launch; the remaining score parts wait for its full timing/integrity receipt. '
        'Evidence: `'+str(dest/'receipt.json')+'`. No metric was requested by preparation.\n')
progress('RESULT 5e/fixed baseline metric pilot prepared: original generation hashes and unique source ownership bound, zero metric/GPU call. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 bind first source-owned train-dev baseline score pilot',
    'Verify original private pilot/audio/ViSQOL inputs as sirvesta128, then submit the immutable CPU score pilot once; keep original Phase R and disjoint baseline generation running.',
    [dest,folder,'docs/v21/BASELINES_TRAIN_DEV.md'])
print(json.dumps(dict(folder=str(folder),plan=str(dest/'distribution.json'))),flush=True)
