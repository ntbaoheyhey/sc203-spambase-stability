"""One pre-submission mount remedy; preserve all partial evidence and exact refs."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import sys
import zlib
sys.path[:0] = ['scripts/v25', 'scripts/v24']
from prepare_t0 import unpack
from prepare_ear_pair import verified
from dispatch_io import read_status, write_json


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    raise RuntimeError('Superseded before submission: use finalize_k3_full_only.py; never recompute completed common support')
    # Historical candidate construction retained below for audit only.
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    receipt = Path('outputs/v28/provenance/k3_mount_remedy_v28b.json')
    assert not receipt.exists(), 'Exactly one v28b mount remedy'
    plan = Path('docs/v28/K3_MOUNT_REMEDY_v28b.md')
    origin = Path('outputs/v25/jobs/v26-k3-score-pilot-p0-r1')
    om = json.loads((origin/'manifest.json').read_text())
    assert om['status'] == 'ERROR' and om['end_utc']
    common = origin/'collected/boundary-score/common/result.json'
    assert any(p['path'] == str(common) and p['sha256'] == sha(common) for p in om['outputs'])
    for pin in om['outputs']:
        assert sha(pin['path']) == pin['sha256']
    deps = []
    for job, root in [('v26-k3-stage-pilot-r1', 'fresh-stage'),
                       ('v26-k3-inference-pilot-r1', 'boundary-inference')]:
        p,m,r = verified(job,root+'/result.json')
        status = read_status(m['account'],m['kernel_ref'])
        assert status == 'COMPLETE' and r['n_sources'] == 16
        deps.append(dict(ref=m['kernel_ref'],status=status,result_sha256=sha(p)))
    folder = Path('outputs/v25/jobs/v26-k3-score-pilot-p0-r2')
    m = json.loads((folder/'manifest.json').read_text())
    meta = json.loads((folder/'kernel-metadata.json').read_text())
    assert m['status'] == 'PREPARED' and m['v28a_profile_pending']
    assert not m.get('start_utc') and not m.get('submission_commit')
    body = unpack(folder/'run.py')
    assert body['spec']['reuse_supports']['common']['sha256'] == sha(common)
    backup = Path('outputs/v28/superseded_k3_error_mount')
    backup.mkdir(exist_ok=False)
    originals = []
    for name in ['run.py','manifest.json','kernel-metadata.json']:
        shutil.copyfile(folder/name,backup/name)
        assert sha(folder/name) == sha(backup/name)
        originals.append(dict(path=str(backup/name),sha256=sha(backup/name)))
    del body['spec']['reuse_supports']
    meta['kernel_sources'].remove(om['kernel_ref'])
    old = (folder/'run.py').read_text(); begin=old.index('BLOB="')+6; end=old.index('"',begin)
    blob=base64.b64encode(zlib.compress(json.dumps(body).encode(),9)).decode()
    code=old[:begin]+blob+old[end:];ast.parse(code)
    m['script_sha256']=hashlib.sha256(code.encode()).hexdigest()
    m['v28b_mount_remedy']=dict(attempt=1,plan=str(plan),plan_sha256=sha(plan),
        removed_error_ref=om['kernel_ref'],complete_inputs=deps,originals=originals,
        preserved_common=dict(path=str(common),sha256=sha(common)),
        restart_partial_error_job=True,primary_support='full',new_transport=False)
    m['inputs'].append(dict(ref=str(plan),sha256=sha(plan)))
    (folder/'run.py').write_text(code)
    write_json(folder/'kernel-metadata.json',meta);write_json(folder/'manifest.json',m)
    write_json(receipt,dict(utc=datetime.now(timezone.utc).isoformat(),**m['v28b_mount_remedy'],
        submitted=False,paired_metric_worker_changed=False))
    print(json.dumps(dict(receipt=str(receipt),complete_dependencies=len(deps),submitted=False)))


if __name__ == '__main__':
    main()
