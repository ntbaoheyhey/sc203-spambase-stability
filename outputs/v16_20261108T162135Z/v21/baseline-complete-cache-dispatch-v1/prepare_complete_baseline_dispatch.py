"""Use the completed cache proof for the final disjoint CPU baseline owners."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0,'scripts/v21')
from phase_r_step import reenter,progress,checkpoint,read,sha,utc

reenter()
root=Path('outputs/v16_20261108T162135Z/v21')
cache=root/'combined-cache-lq-v1'
complete=cache/'runtime-verified.json'
assert subprocess.check_output(['git','show','HEAD:'+str(complete)])==complete.read_bytes()
finished=read(complete)
assert finished['status']=='ALL_PRIVATE_CACHE_RUNTIMES_VERIFIED'
earlier=read(cache/'runtime-ready-v1.json')
assert all(finished['accounts'][account]==pin for account,pin in earlier['accounts'].items())
assert set(finished['accounts'])==set(earlier['accounts'])|set(earlier['pending_accounts'])
for account,pin in finished['accounts'].items():
    assert sha(pin['path'])==pin['sha256']
    assert read(pin['path'])['status']=='PASS_OFFLINE_PINNED_BOOTSTRAP'
    assert read(pin['path'])['target_account']==account
progress('PRE-STEP 5e/final baseline CPU dispatch preparation: authority=AUTHORIZATION.md fix-1/fix-3; duplicate check=committed whole-source ownership, seven existing launches and original last-shard generation receipt; account=none/GPU=0. Read completed five-account cache proof, preserving the earlier four-account receipt and all metric/source hashes.')
dest=root/'baseline-complete-cache-dispatch-v1';dest.mkdir(exist_ok=False)
changes={
    'prepare_baseline_score_parts_ready.py':('prepare_baseline_score_parts_complete.py',"cache/'runtime-ready-v1.json'","cache/'runtime-verified.json'"),
    'submit_baseline_score_part_ready.py':('submit_baseline_score_part_complete.py',"cache/'runtime-ready-v1.json'","cache/'runtime-verified.json'"),
    'run_ready_baseline_parts_v2.py':('run_ready_baseline_parts_complete.py','submit_baseline_score_part_ready.py','submit_baseline_score_part_complete.py'),
}
records=[]
for original,(name,old,new) in changes.items():
    source=Path('.qa/v21/scripts')/original
    data=source.read_text();assert data.count(old)==1
    target=source.with_name(name);assert not target.exists()
    target.write_text(data.replace(old,new))
    subprocess.run(['python3','-m','py_compile',str(target)],check=True)
    shutil.copyfile(target,dest/name)
    records.append(dict(original=str(source),before_sha256=sha(source),prepared=str(target),after_sha256=sha(target)))
blocked=root/'private-grants/2026-11-10T230323.917019+0000/result.json'
failure=read(blocked)
assert failure['error_type']=='BlockingIOError' and failure['permission_writes']==0
assert failure['http_status'] is None
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## '+utc()+' — last-shard permission observer diagnosis\n\n- Item: prior aajayagh grant preflight collided with a local account lock before any permission write.\n- Evidence: `'+str(blocked)+'`; BlockingIOError, permission_writes=0, no HTTP status.\n- Attempts: one local lock refusal, zero remote grant attempts in that operation.\n- Next alternative: run the original private grant/readback after the competing observer exits, then verify the recipient and submit the unchanged unique owner.\n- User decision: none; fix-1 permits local-tool repair and fix-3 permits this existing private scope.\n')
(dest/'receipt.json').write_text(json.dumps(dict(utc=utc(),status='FINAL_BASELINE_DISPATCH_USES_COMPLETE_CACHE_PROOF',cache_proof=dict(path=str(complete),sha256=sha(complete)),changes=records,prior_grant_diagnosis=dict(path=str(blocked),sha256=sha(blocked)),metric_sources_changed=False,metric_calls=0,gpu_hours=0),indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
progress('RESULT 5e/final baseline dispatch: five cache runtimes hash-verified; prior local-lock collision diagnosed before another private grant. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 bind final baseline dispatch to complete cache proof','Prepare the absent baseline-score-dev4-part1 bundle and dispatch both original disjoint dev4 owners after recipient verification.',[dest,'docs/v21/BLOCKED.md'])
