"""Diagnose the original no-CUDA render and prepare one unchanged-science owner."""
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

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import pack, BASE

reenter()
original = BASE/'extension-render-3'
root = BASE.parent/'v21'
dest = BASE.parent/'v22/extension-render-3-cuda-recovery-v1'
name = 'extension-render-3-cuda-r1'
account = 'mnhcutephoomaique'
assert not dest.exists() and not (BASE/name).exists()
progress('PRE-STEP v22/R diagnose original render-3 CUDA failure and prepare recovery: authority=AUTHORIZATION.md v22 section 1/5c/5e; duplicate check=original ERROR, completed=0, no stage receipts, existing collection and GPU accounting; account=mnhcutephoomaique prospective, GPU=0 in preparation. Scientific payload and original seals preserved; no submit.')
pins = []
for path in [original/'latest-status.json', original/'metadata-collection.json', original/'gpu-accounting.json', original/'collected/kernel.redacted.log', original/'collected/generated/result.json', original/'collected/extension-render/failure.json']:
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == path.read_bytes(), path
    pins.append(dict(path=str(path), sha256=sha(path)))
assert read(original/'latest-status.json')['status'] == 'ERROR'
collection = read(original/'metadata-collection.json')
assert all(sha(p['path']) == p['sha256'] for p in collection['files'])
generated = read(original/'collected/generated/result.json')
assert generated['completed'] == generated['metric_calls'] == 0 and generated['rows'] == []
assert read(original/'collected/extension-render/failure.json')['stage_receipts'] == []
log = '\n'.join(row.get('data', '') for row in read(original/'collected/kernel.redacted.log'))
assert 'torch.cuda.is_available()' in log and 'AssertionError' in log and 'PASS_OFFLINE_PINNED_BOOTSTRAP' in log
prior_gpu = BASE/'extension-render-4/collected/extension-render/result.json'
assert prior_gpu.exists()
assert read(prior_gpu)['status'] == 'COMPLETE_REGISTERED_EXTENSION_RENDERS'
bootstrap = read(root/'combined-cache-lq-v1/runtime-verified.json')['accounts'][account]
assert sha(bootstrap['path']) == bootstrap['sha256']
assert read(bootstrap['path'])['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
oldplan = root/'phase-r-extension-render-v1/part-3/plan.json'
oldjob = read(oldplan)['jobs'][0]
meta = read(original/'spec.json')
tree = ast.parse(Path(meta['script']).read_text())
encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
bundle = json.loads(zlib.decompress(base64.b64decode(encoded)))
spec = copy.deepcopy(bundle['spec'])
assert spec == read(original/'inputs.json')
spec['offline_bootstrap']['account'] = account
dest.mkdir(parents=True)
diagnosis = dict(utc=utc(), status='DIAGNOSED_PRE_METRIC_INFRASTRUCTURE_NO_CUDA', original_folder=str(original), original_evidence=pins,
    observations=['Submission metadata requested private T4; runtime torch.cuda.is_available assertion failed.', 'Offline pinned bootstrap passed; zero completed clips, zero scientific metrics, no completed stage.', 'Actual cause of absent CUDA drivers is unproven; do not claim a scientific or package-pin failure.'],
    attempts=dict(original=1, recoveries_prepared=1, recoveries_submitted=0, post_metric=0),
    remedy='Move unchanged numerical worker and source support to mnhcutephoomaique, which completed original extension-render-4 under pinned offline runtime; require fresh quota and private input verification.',
    passing_gpu_owner=dict(path=str(prior_gpu), sha256=sha(prior_gpu)), bootstrap=bootstrap, metric_calls=0, gpu_hours=0)
(dest/'diagnosis.json').write_text(json.dumps(diagnosis, indent=2)+'\n')
local = Path('.qa/v21/scripts')/name
local.mkdir(exist_ok=False)
files = {}
for filename, content in bundle['files'].items():
    path = local/filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    files[filename] = str(path)
subprocess.run(['python3', '-m', 'py_compile', *[p for p in files.values() if p.endswith('.py')]], check=True)
entry = ('from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
         'import unittest\nfrom test_extension_render import ExtensionRenderTests\n'
         'tested=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ExtensionRenderTests))\n'
         'assert tested.wasSuccessful() and tested.testsRun==8\n'
         'from extension_render_worker import main\nmain(bundle["spec"])')
target = pack(name, account, files, entry, spec, gpu=True, timeout=meta['timeout_s'], datasets=meta['datasets'], kernels=meta['kernels'])
mapping = dest/'asset-mapping.json'
newmeta = read(target/'spec.json')
newmeta['asset_mapping'] = str(mapping)
(target/'spec.json').write_text(json.dumps(newmeta, indent=2)+'\n')
job = dict(oldjob, account=account, folder=str(target), asset_mapping=str(mapping), spec_sha256=sha(target/'spec.json'), required_bootstrap=bootstrap,
           failed_original=dict(path=str(dest/'diagnosis.json'), sha256=sha(dest/'diagnosis.json')))
plan = dict(utc=utc(), status='PREPARED_NO_CUDA_INFRASTRUCTURE_RECOVERY', jobs=[job],
    original_spec=dict(path=str(original/'spec.json'), sha256=sha(original/'spec.json')),
    numerical_worker_hashes_unchanged={key:hashlib.sha256(value.encode()).hexdigest() for key,value in bundle['files'].items()},
    only_payload_change='offline_bootstrap.account; source IDs, workers, model/metric pins and timeout unchanged', metric_calls=0, gpu_hours=0, training=False)
(dest/'plan.json').write_text(json.dumps(plan, indent=2)+'\n')
shutil.copyfile(__file__, dest/Path(__file__).name)
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## '+utc()+' — extension-render-3 no CUDA diagnosed\n\n'
      '- Item: original private T4 job failed its CUDA availability guard before any completed clip or metric. Underlying platform cause remains unproven.\n'
      '- Evidence: `'+str(dest/'diagnosis.json')+'`; original log, collection and GPU accounting preserved.\n'
      '- Attempts: one failed original; one infrastructure recovery prepared, not submitted.\n'
      '- Next alternative: same numerical bundle on mnhcutephoomaique, after private source/model access and fresh quota; original extension-codec-3 remains running and is never replaced.\n'
      '- User decision: none within v22 pre-metric recovery scope; no scientific/runtime gate waived.\n')
progress('RESULT v22/R render-3 diagnosis recorded; immutable unchanged-science recovery prepared with passing prior GPU/runtime evidence. '+str(dest/'plan.json'))
checkpoint('v22 diagnose absent CUDA and prepare render recovery', 'Verify recovery private model/audio access and fresh quota, then launch only this new diagnosed owner; continue unique extension CPU scorers.', [dest, target, 'docs/v21/BLOCKED.md'])
print(json.dumps(dict(status=plan['status'], plan=str(dest/'plan.json'))))
