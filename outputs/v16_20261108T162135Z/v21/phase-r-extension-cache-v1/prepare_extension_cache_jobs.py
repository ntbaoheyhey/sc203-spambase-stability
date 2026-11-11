"""Package six unique cache-only extension owners; no audio/model/metric execution."""
import copy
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
extension = root/'phase-r-extension-v1'
dest = root/'phase-r-extension-cache-v1'
assert not dest.exists()
manifest_path = extension/'new-sources.json'
provenance_path = extension/'cache-provenance.json'
for path in [manifest_path,provenance_path,extension/'audit.json']:
    assert subprocess.check_output(['git','show','HEAD:'+str(path)]) == path.read_bytes()
manifest = read(manifest_path)
provenance = read(provenance_path)
assert len(manifest['sources']) == 60 and len(manifest['rows']) == 420
accounts = [('aajayagh','bootstrap-cache-v2-aaj'),('lquangnhtt','bootstrap-cache-v2-lq'),
    ('sirvesta128','bootstrap-sir-offline'),('mnhcutephoomaique','bootstrap-cache-v2-mnh'),
    ('vientaifjs','bootstrap-cache-v2-vien'),('tietietie','bootstrap-cache-v2-tiet')]
progress('PRE-STEP R/extension cache CPU bundles: authority=registered one-time extension and AUTHORIZATION.md fix-3; duplicate check=frozen new sixty-source manifest, unique absent six job folders, original forty/FGD cohorts excluded; six approved accounts, CPU/GPU=0. Each account has a passing pinned offline bootstrap; launch still requires exact recipient access. No audio downloaded or metric/model call.')
dest.mkdir()
files = {'extension_cache_worker.py':'.qa/v21/scripts/extension_cache_worker.py',
    'test_extension_cache.py':'.qa/v21/scripts/test_extension_cache.py',
    'fgd_prefetch_worker.py':'.qa/v21/scripts/fgd_prefetch_worker.py',
    'offline_bootstrap_worker.py':'.qa/v21/scripts/offline_bootstrap_worker.py',
    'kaggle_runtime.py':'scripts/v20/kaggle_runtime.py',
    'sonic_panel/__init__.py':'src/sonic_panel/__init__.py',
    'sonic_panel/fgd_contracts.py':'src/sonic_panel/fgd_contracts.py',
    'extension-manifest.json':str(manifest_path),'cache-provenance.json':str(provenance_path),
    'wheels-expected.json':str(root/'offline-wheels-v1/expected.json')}
subprocess.run(['python3','-m','py_compile',*[path for path in files.values() if path.endswith('.py')],
    'scripts/v21/state_checkpoint.py','.qa/v21/scripts/poll_active_bounded.py'],check=True)
pins = {pin['shard']:pin for pin in provenance['files']}
entry = ('from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
    'import unittest\nfrom test_extension_cache import ExtensionCacheTests\n'
    'tested=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ExtensionCacheTests))\n'
    'assert tested.wasSuccessful() and tested.testsRun==8\n'
    'from extension_cache_worker import main\nmain(bundle["spec"])')
jobs = []
for index,(account,bootstrap_name) in enumerate(accounts,1):
    original = BASE/bootstrap_name
    proof_path = original/'collected/offline-bootstrap/result.json'
    proof = read(proof_path)
    assert subprocess.check_output(['git','show','HEAD:'+str(proof_path)]) == proof_path.read_bytes()
    assert proof['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP' and proof['target_account'] == account
    old = read(original/'inputs.json')
    bootstrap = copy.deepcopy(old.get('offline_bootstrap',old))
    assert bootstrap['account'] == account and bootstrap['expected_sha256'] == sha(files['wheels-expected.json'])
    selected = manifest['sources'][(index-1)*10:index*10]
    rows = [r for r in manifest['rows'] if r['source_id'] in selected]
    assert len(selected) == 10 and len(rows) == 70
    shards = sorted({r['shard'] for r in rows})
    refs = sorted({pins[name]['owner_ref'] for name in shards})
    inputs = dict(account=account,source_ids=selected,rows=rows,dataset_revision=manifest['dataset_revision'],
        manifest=dict(path='extension-manifest.json',sha256=sha(manifest_path)),
        cache_provenance=dict(path='cache-provenance.json',sha256=sha(provenance_path)),
        source_refs=refs,offline_bootstrap=bootstrap,source_hashes={name:sha(path) for name,path in files.items()},
        worker_timeout_s=3600,purpose='Registered Phase R one-time extension; cache-only CPU materialization; no model/metric/FGD training',
        required_bootstrap=dict(path=str(proof_path),sha256=sha(proof_path)))
    folder = pack('extension-audio-'+str(index),account,files,entry,inputs,timeout=5400,
        kernels=refs,datasets=read(original/'spec.json')['datasets'])
    job = dict(account=account,folder=str(folder),source_ids=selected,source_refs=refs,shards=shards,
        sources=10,samples=70,stored_bytes_to_verify=sum(pins[name]['size'] for name in shards),
        bootstrap=inputs['required_bootstrap'],spec_sha256=sha(folder/'spec.json'))
    jobs.append(job)
    (dest/('account-'+str(index)+'.json')).write_text(json.dumps(dict(utc=utc(),jobs=[job]),indent=2)+'\n')
assert len({sid for job in jobs for sid in job['source_ids']}) == 60
plan = dict(utc=utc(),status='PREPARED_REQUIRES_RECIPIENT_ACCESS',jobs=jobs,metric_calls=0,gpu_hours=0,
    selection=False,training=False,hf_audio_downloads=0,mac_audio_downloads=0)
(dest/'distribution.json').write_text(json.dumps(plan,indent=2)+'\n')
grant_jobs = [dict(job,source_refs=[ref for ref in job['source_refs'] if ref.split('/')[0] != job['account']]) for job in jobs]
(dest/'grants.json').write_text(json.dumps(dict(utc=utc(),jobs=grant_jobs),indent=2)+'\n')
for name in ['extension_cache_worker.py','test_extension_cache.py','prepare_extension_cache_jobs.py','poll_active_bounded.py']:
    shutil.copyfile(Path('.qa/v21/scripts')/name,dest/name)
receipt = dict(utc=utc(),status=plan['status'],local_integrity_tests_passed=8,
    local_test_command='python3 .qa/v21/scripts/test_extension_cache.py',
    test_scope='reject test/FGD rows, incomplete variants, duplicate IDs/sources, unregistered sources, wrong owner hashes and unsafe mounted paths',
    runtime_tests='same eight tests execute before extraction in every pinned CPU bundle',
    new_jobs=0,metric_calls=0,model_calls=0,gpu_hours=0,source_ids_disjoint=True)
(dest/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
with Path('docs/v21/PHASE_R_EXTENSION.md').open('a') as stream:
    stream.write('\n## '+utc()+' — cache materialization prepared\n\n'
        'Six disjoint 10-source CPU bundles use all six approved profiles and their passing pinned offline-bootstrap receipts. '
        'Eight local integrity tests passed; each bundle repeats them in its pinned runtime before reading actual audio. '
        'Only mounted, rehashed whole train shards are read; no HF or Mac audio download occurs. '
        'Each selected decoded clip gets a first-seen receipt and the original PCM16 export convention. '
        'Plan: `'+str(dest/'distribution.json')+'`. Recipient private input verification remains required before each sole submission.\n')
progress('RESULT R/extension cache bundles prepared: six accounts, ten complete new train sources each; eight integrity tests passed; original evidence and ongoing baseline collector preserved. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 prepare six cache-only Phase R extension owners',
    'Verify private cache grants and recipient listings, then submit each committed extension-audio owner once; continue baseline monitoring.',
    [dest,*[job['folder'] for job in jobs],'scripts/v21/state_checkpoint.py','docs/v21/PHASE_R_EXTENSION.md'])
print(json.dumps(dict(status=receipt['status'],jobs=len(jobs),plan=str(dest/'distribution.json'))),flush=True)
