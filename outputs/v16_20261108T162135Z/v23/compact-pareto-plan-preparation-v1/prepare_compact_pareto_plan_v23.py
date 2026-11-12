"""Prepare a Kaggle-only byte-preserving compact export of the frozen plan."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack

docs = reenter()
dest = BASE.parent/'v23/compact-pareto-plan-preparation-v1'
name = 'blend-plan-compact-v23'
assert not dest.exists() and not (BASE/name).exists()
original = BASE/'blend-plan-joint-r2-v23'
identity = read(original/'submission.json')
assert read(original/'summary-collection.json')['status'] == 'COMPLETE'
ref = identity['ref'].removeprefix('/code/')
root = original/'collected-summary/joint-request-plan'
pins = []
for name_ in ['freeze.json','request-plan.json','f0-pq-plan.json']:
    p = root/name_
    assert subprocess.check_output(['git','show','HEAD:'+str(p)]) == p.read_bytes()
    pins.append(dict(name=name_, sha256=sha(p), bytes=p.stat().st_size))
progress('PRE-STEP v23/compact frozen-plan transport: authority=V change 2/W.6/5e; duplicate check=original COMPLETE planner preserved, no compact transport identity; account=lquangnhtt/CPU/GPU=0. Prepare one Kaggle-only byte-copy of three original frozen JSON files to avoid repeatedly mounting/traversing inherited report trees. No planner rerun, request reassignment, audio, metric or local analysis.')
dest.mkdir(parents=True)
worker = dest/'compact_pareto_plan_worker.py'
worker.write_text('''import hashlib,json,shutil,time
from pathlib import Path

def main(spec):
    started=time.monotonic()
    assert not Path('STOP').exists()
    source=Path('/kaggle/input/notebooks')/spec['original_ref']/'joint-request-plan'
    out=Path('joint-request-plan');out.mkdir(exist_ok=False)
    records=[]
    for item in spec['pins']:
        p=source/item['name']
        assert p.is_file() and not p.is_symlink()
        assert p.stat().st_size==item['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256']
        target=out/item['name'];shutil.copyfile(p,target)
        assert target.stat().st_size==item['bytes'] and hashlib.sha256(target.read_bytes()).hexdigest()==item['sha256']
        records.append(item)
        print(json.dumps(dict(phase='COPIED_ORIGINAL_FROZEN_JSON',**item)),flush=True)
    report=dict(status='VERIFIED_BYTE_IDENTICAL_COMPACT_PLAN',original_ref=spec['original_ref'],original_version=spec['original_version'],
        files=records,source_hashes=spec['source_hashes'],metric_calls=0,statistical_calls=0,model_calls=0,audio_calls=0,gpu_hours=0,
        original_request_ownership_unchanged=True,wall_seconds=time.monotonic()-started)
    Path('compact-plan-result.json').write_text(json.dumps(report,indent=2)+'\\n')
    print(json.dumps(report),flush=True)
''')
spec = dict(account='lquangnhtt', original_ref=ref, original_version=identity['version'], pins=pins,
            source_hashes={worker.name:sha(worker)})
folder = pack(name,spec['account'],{worker.name:str(worker)},
    'from compact_pareto_plan_worker import main\nmain(bundle["spec"])',spec,timeout=3600,kernels=[ref])
record=dict(utc=utc(),documents=docs,status='PREPARED_COMPACT_FROZEN_PLAN_TRANSPORT',folder=str(folder),
    original_identity=identity,pins=pins,byte_count=sum(p['bytes'] for p in pins),local_scientific_calls=0,gpu_hours=0,
    reason='Global rglob in original scorer traverses planner metadata echoes before scoring; transport retains only exact required JSON and all pinned hashes.')
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
progress('RESULT v23/compact frozen-plan transport prepared; evidence='+str(dest/'receipt.json'))
checkpoint('v23 prepare compact frozen Pareto metadata',
    'Verify/submit unique compact metadata copy; retain original plan and seals. Collect direct mount probe and original F0 gates. Scorer recovery still requires hash-verified transport and passing mount certificate.', [dest,folder])
print(json.dumps(dict(status=record['status'],folder=str(folder),bytes=record['byte_count'])),flush=True)
