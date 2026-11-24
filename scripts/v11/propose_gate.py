"""Create an unapplied gate-only patch and immutable inventory."""
import pathlib,re,json,hashlib,difflib,datetime
P=pathlib.Path;out=P('outputs/v11_20261107T134644Z');v8=P('outputs/v8_20261107T051659Z');assert not P('STOP').exists()
sha=lambda p:hashlib.sha256(P(p).read_bytes()).hexdigest()
files=list(P('scripts/v8').glob('*.py'))+list(P('src/sonic_v8').glob('*.py'))
inventory=[];changes={};patch=[]
for p in sorted(files):
 before=p.read_text()
 for n,l in enumerate(before.splitlines(),1):
  if re.search(r'\b(?:60|58)\b|cap|gate|budget',l,re.I):inventory.append({'file':str(p),'line':n,'text':l})
 # Operational files only; never substitute frequency bands, model, metric, cohort or thresholds.
 if p.name in ['continue_r2.py','audit_registry.py','verify_r2.py','report_r2.py','collect_r2.py','resume_after_upload.py','submit_r2.py']:
  after=re.sub(r'\b58\b','34',before);after=re.sub(r'\b60\b','36',after)
  if after!=before:
   changes[str(p)]={'before_sha256':sha(p),'proposed_after_sha256':hashlib.sha256(after.encode()).hexdigest()}
   patch+=difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/'+str(p),tofile='b/'+str(p))
p=v8/'budget-ledger.json';before=p.read_text();d=json.loads(before);d.update(phase_cap_t4_hours=36,gpu_submission_limit_t4_hours=34,remaining_to_submission_limit=34-d['charged_t4_hours']);after=json.dumps(d,ensure_ascii=False,indent=2,sort_keys=True)+'\n';patch+=difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/'+str(p),tofile='b/'+str(p));changes[str(p)]={'before_sha256':sha(p),'proposed_after_sha256':hashlib.sha256(after.encode()).hexdigest()}
pp=out/'gate-amendment-PROPOSED.patch';pp.write_text(''.join(patch))
locks={str(p):{'sha256':sha(p),'dependencies':json.loads(p.read_text())['files']} for p in [v8/'r1-lock.json',v8/'audio-adapter-lock.json',v8/'r2-analysis-code-lock.json']}
r={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PROPOSED_NOT_APPLIED','reason':'người dùng đặt trần 36, dự phòng 2, gate 34; XAC_NHAN_3 trống nên chưa áp dụng','before':{'cap':60,'gate':58,'reserve':2},'after_proposed':{'cap':36,'gate':34,'reserve':2},'files':changes,'inventory':inventory,'locks_unchanged':locks,'patch':str(pp),'patch_sha256':sha(pp),'dependency_note':'continue_r2/report_r2 are sealed dependencies; future approval requires additive amendment binding proposed hashes, never overwriting old locks','production_safe_to_launch':False}
(out/'gate-amendment-PROPOSED-20261107T1352Z.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(len(inventory),'inventory lines;',len(changes),'proposed files; no operational mutation')
