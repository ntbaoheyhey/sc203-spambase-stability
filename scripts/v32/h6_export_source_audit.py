"""Static H6 source compatibility inspection; no audio, model or score execution."""
from pathlib import Path
from datetime import datetime,timezone
import ast,hashlib,json,shutil,subprocess,sys
sys.path.insert(0,'scripts/v25')
from account_pool import c1_guard
c1_guard();root=Path.cwd();assert shutil.disk_usage(root).free>=50e9
source=Path('outputs/v24/run7000_discovery/auto_s15.py')
plan=Path('outputs/v30/f8/candidate_plan.json')
raw=source.read_bytes();tree=ast.parse(raw);candidate=json.loads(plan.read_bytes())
writes=[]
for node in ast.walk(tree):
 if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name) and node.func.value.id=='sf' and node.func.attr=='write':
  keyword=next((x for x in node.keywords if x.arg=='subtype'),None)
  assert keyword is not None and isinstance(keyword.value,ast.Constant)
  writes.append(dict(line=node.lineno,subtype=keyword.value.value,expression=ast.unparse(node)))
assert len(writes)==1 and writes[0]['subtype']=='PCM_16'
assert candidate['candidate']['export']=='FLOAT' and not candidate['official_test_execution_authorized']
sha=lambda b:hashlib.sha256(b).hexdigest()
tracked=subprocess.check_output(['git','ls-files','--',str(source)],text=True).strip()
receipt=dict(utc=datetime.now(timezone.utc).isoformat(),status='SOURCE_EXPORT_CONTRACT_MISMATCH_ONLY',
 source_path=str(source),source_sha256=sha(raw),source_bytes=len(raw),source_tracked=bool(tracked),
 candidate_plan_path=str(plan),candidate_plan_sha256=sha(plan.read_bytes()),
 source_write_calls=writes,candidate_export=candidate['candidate']['export'],
 scope='One cached historical source file; no runtime or cohort-wide output-byte verification',
 remote_source_version_verified=False,remote_waveform_bytes_verified=False,whole_cohort_reuse_ruled=False,
 exact_config_reuse_authorized=False,official_test_execution_authorized=False,
 local_audio_reads=0,local_metric_or_model_execution=False,submissions=0,
 metadata_exposure_disclosure='An earlier broad text search printed embedded historical case metadata including author-provided content-score fields. No new evaluation, selection, tuning or outcome inference was performed; no pristine-test claim is made.',
 limits=['Source contract differs from candidate snapshot; neither is a final Method B freeze',
 'No proof that cached source equals every historical runtime or all 7000 outputs',
 'No waveform conversion, rescoring, deletion or automatic reuse/recompute authorization'],
 review_script_sha256=sha(Path(__file__).read_bytes()))
out=Path('outputs/v32/provenance/h6_export_source_audit.json')
with out.open('x') as f:f.write(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({k:receipt[k] for k in ['status','source_sha256','candidate_plan_sha256','source_tracked','source_write_calls']}))
