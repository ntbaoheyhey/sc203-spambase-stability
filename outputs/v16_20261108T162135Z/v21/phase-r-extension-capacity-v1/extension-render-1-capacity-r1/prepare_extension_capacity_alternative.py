"""Rebind only a proven uncreated owner to another approved account."""
import argparse
import ast
import base64
import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

sys.path[:0] = ['scripts/v21','scripts/v20','scripts/v16']
from phase_r_step import checkpoint,progress,reenter,read,sha,utc
from pack_job import pack,BASE
from remote_v20c import ACCOUNTS

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('folder',type=Path)
p.add_argument('account',choices=ACCOUNTS)
args = p.parse_args()
reenter()
folder = args.folder
assert folder.parent == BASE and folder.name.startswith('extension-')
rejection = folder/'rejected-no-job.json'
assert read(rejection)['status'] == 'REJECTED_NO_JOB'
assert read(rejection)['original_submission']['sha256'] == sha(folder/'submission.json')
identity = read(folder/'submission.json')
assert identity['ref'] == '' and identity['kernel_id'] == identity['version'] == 0
original = read(folder/'spec.json')
assert args.account != original['account']
part = int(folder.name.split('-')[-1])
root = BASE.parent/'v21'
oldplan = root/'phase-r-extension-render-v1'/('part-'+str(part))/'plan.json'
oldjob = read(oldplan)['jobs'][0] if original['gpu'] else read(oldplan)['cpu_job']
name = folder.name+'-capacity-r1'
dest = root/'phase-r-extension-capacity-v1'/name
assert not dest.exists() and not (BASE/name).exists()
ready = read(root/'combined-cache-lq-v1/runtime-verified.json')['accounts'][args.account]
assert sha(ready['path']) == ready['sha256']
assert read(ready['path'])['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
for path in [rejection,folder/'spec.json',Path(original['script']),oldplan]:
    assert subprocess.check_output(['git','show','HEAD:'+str(path)]) == path.read_bytes()
tree = ast.parse(Path(original['script']).read_text())
encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr == 'b64decode']
payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
assert payload['spec'] == read(folder/'inputs.json')
spec = copy.deepcopy(payload['spec'])
spec['offline_bootstrap']['account'] = args.account
assert read(ready['path'])['archive_sha256'] == spec['offline_bootstrap']['archive_sha256']
progress('PRE-STEP R/extension capacity alternative '+name+': authority=AUTHORIZATION.md fix-3 alternate-account scope; duplicate check=one refused request, zero identity and committed complete owner listing, no created kernel or replacement folder; account='+args.account+', preparation/GPU=0. Preserve source support, scientific worker bytes and original rejection; exact input/asset/quota checks precede launch.')
dest.mkdir(parents=True)
local = Path('.qa/v21/scripts')/name
local.mkdir(exist_ok=False)
files = {}
for filename,data in payload['files'].items():
    path = local/filename
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(data)
    files[filename] = str(path)
pyfiles = [path for path in files.values() if path.endswith('.py')]
subprocess.run(['python3','-m','py_compile',*pyfiles],check=True)
entry = ('from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
    'import unittest\nfrom test_extension_render import ExtensionRenderTests\n'
    'tested=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ExtensionRenderTests))\n'
    'assert tested.wasSuccessful() and tested.testsRun==8\n'
    'from extension_render_worker import main\nmain(bundle["spec"])')
target = pack(name,args.account,files,entry,spec,gpu=original['gpu'],timeout=original['timeout_s'],datasets=original['datasets'],kernels=original['kernels'])
mapping = dest/'asset-mapping.json'
meta = read(target/'spec.json'); meta['asset_mapping'] = str(mapping)
(target/'spec.json').write_text(json.dumps(meta,indent=2)+'\n')
job = dict(oldjob,account=args.account,folder=str(target),asset_mapping=str(mapping),
    spec_sha256=sha(target/'spec.json'),required_bootstrap=ready,
    uncreated_original=dict(path=str(rejection),sha256=sha(rejection)))
plan = dict(utc=utc(),status='PREPARED_EQUIVALENT_UNCREATED_OWNER',jobs=[job],
    original_spec=dict(path=str(folder/'spec.json'),sha256=sha(folder/'spec.json')),
    numerical_worker_hashes_unchanged={name:hashlib.sha256(data.encode()).hexdigest() for name,data in payload['files'].items()},
    only_payload_change='offline_bootstrap.account updated to actual allowed recipient',
    metric_calls=0,gpu_hours=0,training=False)
(dest/'plan.json').write_text(json.dumps(plan,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## '+utc()+' — equivalent capacity alternative prepared\n\n'
        '- Item: '+folder.name+' was never created.\n- Evidence: `'+str(rejection)+'`; new immutable plan `'+str(dest/'plan.json')+'`.\n'
        '- Attempts: original refused request retained; alternative not submitted.\n'
        '- Next alternative: use '+args.account+' after recipient input/model verification and fresh session/quota checks; identical scientific files and source support.\n'
        '- User decision: none within fix-3; no integrity or scientific gate waived.\n')
progress('RESULT R/extension capacity alternative prepared: '+name+', no remote job or metric, original refusal preserved; evidence='+str(dest/'plan.json'))
checkpoint('v21 prepare equivalent capacity alternative '+name,
    'Verify private datasets and original input access for the equivalent owner, then submit only after fresh session/quota feasibility; preserve all active jobs.',[dest,target,'docs/v21/BLOCKED.md'])
print(json.dumps(dict(plan=str(dest/'plan.json'),folder=str(target),status=plan['status'])),flush=True)
