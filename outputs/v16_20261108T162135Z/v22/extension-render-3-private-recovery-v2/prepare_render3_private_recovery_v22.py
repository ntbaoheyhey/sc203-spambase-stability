"""Bind the one diagnosed recovery to the completed private original-byte copy."""
import ast
import base64
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zlib
sys.path[:0] = ['scripts/v21','scripts/v20','scripts/v16']
from phase_r_step import checkpoint, progress, reenter, read, sha, utc
from common import artifact
from pack_job import pack, BASE

reenter()
oldroot = BASE.parent/'v22/extension-render-3-cuda-recovery-v1'
transfer = BASE.parent/'v22/render3-private-transfer-v1'
dest = BASE.parent/'v22/extension-render-3-private-recovery-v2'
name = 'extension-render-3-private-r1'
assert not dest.exists() and not (BASE/name).exists()
oldplan = read(oldroot/'plan.json')
oldjob, = oldplan['jobs']
old = Path(oldjob['folder'])
assert not (old/'submission-intent.json').exists() and not (old/'submission.json').exists()
assert not any(r['ref']==read(old/'spec.json')['ref'] for r in read(BASE/'kaggle-runs.json')['runs'])
verified = read(transfer/'verified.json')
assert verified['status']=='VERIFIED_PRIVATE_ORIGINAL_INPUT_COPY' and verified['private']
assert subprocess.check_output(['git','show','HEAD:'+str(transfer/'verified.json')])==(transfer/'verified.json').read_bytes()
assert sha(oldjob['failed_original']['path'])==oldjob['failed_original']['sha256']
progress('PRE-STEP v22/R private render recovery binding: authority=AUTHORIZATION.md v22 pre-metric remedies/private provisioning; duplicate check=original render ERROR with zero completed clips, prior cuda-r1 never submitted, original audio/codec COMPLETE retained; account=mnhcutephoomaique prospective/GPU=0. Only replace inaccessible mounts with verified byte-identical private copies; scientific payload unchanged.')
meta = read(old/'spec.json')
tree = ast.parse(Path(meta['script']).read_text())
encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='b64decode']
bundle = json.loads(zlib.decompress(base64.b64decode(encoded)))
inputs=read(old/'inputs.json')
assert bundle['spec']==inputs
proven = read(BASE/'extension-render-4/spec.json')
datasets = proven['datasets']+[verified['dataset']]
local=Path('.qa/v21/scripts')/name
local.mkdir(exist_ok=False)
files={}
for filename,content in bundle['files'].items():
    path=local/filename;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(content);files[filename]=str(path)
subprocess.run(['python3','-m','py_compile',*[v for k,v in files.items() if k.endswith('.py')]],check=True)
entry = ('from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
    'import unittest\nfrom test_extension_render import ExtensionRenderTests\n'
    'tested=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ExtensionRenderTests))\n'
    'assert tested.wasSuccessful() and tested.testsRun==8\n'
    'from extension_render_worker import main\nmain(bundle["spec"])')
folder=pack(name,meta['account'],files,entry,inputs,gpu=True,timeout=meta['timeout_s'],datasets=datasets,kernels=[])
dest.mkdir()
mapping=dest/'asset-mapping.json'
newmeta=read(folder/'spec.json');newmeta['asset_mapping']=str(mapping)
(folder/'spec.json').write_text(json.dumps(newmeta,indent=2)+'\n')
job=dict(oldjob,folder=str(folder),asset_mapping=str(mapping),spec_sha256=sha(folder/'spec.json'),source_refs=[],
    private_audio_copy=artifact(transfer/'verified.json'))
result=dict(utc=utc(),status='PREPARED_PRIVATE_MOUNT_RECOVERY_NOT_SUBMITTED',jobs=[job],
    original_diagnosis=oldjob['failed_original'],prior_unsubmitted_plan=artifact(oldroot/'plan.json'),
    private_audio_copy=artifact(transfer/'verified.json'),original_audio_result=oldjob['audio_result'],
    unchanged_payload_sha256=meta['payload_sha256'],new_payload_sha256=newmeta['payload_sha256'],
    numerical_worker_hashes=oldplan['numerical_worker_hashes_unchanged'],
    only_change='Dataset mounts: use previously successful pinned lquangnhtt model/wheel datasets and recipient-owned original-byte audio copy; no kernel source dependency.',
    infrastructure_recoveries_submitted=0,metric_calls=0,gpu_hours=0)
assert newmeta['payload_sha256']==meta['payload_sha256']
(dest/'plan.json').write_text(json.dumps(result,indent=2)+'\n')
(dest/'prepare_render3_private_recovery_v22.py').write_text(Path(__file__).read_text())
progress('RESULT v22/R private recovery prepared: exact numerical payload retained; previous unsubmitted candidate preserved; evidence='+str(dest/'plan.json'))
checkpoint('v22 bind original-byte private render recovery',
    'Verify current private model/wheel/audio datasets and original hashes; submit this sole recovery only after fresh quota. Poll original scorers and continue DFT/research.',[dest,folder])
print(json.dumps(dict(status=result['status'],plan=str(dest/'plan.json'))),flush=True)
