"""Read-only C1 hash/AST intake of committed C4 infrastructure evidence."""
from pathlib import Path
from datetime import datetime, timezone
import ast, base64, hashlib, json, shutil, subprocess, sys, zlib
sys.path[:0]=['scripts/v25','scripts/v24']
from account_pool import c1_guard, metadata
from dispatch_io import exact_ref_before_submit
from kaggle_access import authenticate
c1_guard(); ROOT=Path.cwd(); assert shutil.disk_usage(ROOT).free>=50e9
PIN='7218953a381a7c06cdbb869cf50446682da715c1'
cache={}
def blob(pin,path):
 key=(pin,path)
 if key not in cache:cache[key]=subprocess.check_output(['git','show',pin+':'+path])
 return cache[key]
def obj(pin,path):return json.loads(blob(pin,path))
def sha(b):return hashlib.sha256(b).hexdigest()
subprocess.run(['git','merge-base','--is-ancestor',PIN,'origin/lane/c4-baselines'],check=True)
intakes=[]
for job in ['c4-source-records-p0-r1','c4-source-records-p1-r1','c4-sm0-cli-r1']:
 proof_path='outputs/lanes/c4/provenance/'+job+'_verified.json';proof=obj(PIN,proof_path)
 base='outputs/lanes/c4/jobs/'+job+'/';m=obj(PIN,base+'manifest.json');sub=proof['submission_commit']
 assert m['status']=='COMPLETE' and m['submission_commit']==sub and proof['all_pass']
 assert not m['new_test_compute'] and m['authority']==dict(phase='smoke',official_split='train')
 run=blob(PIN,base+'run.py');assert run==blob(sub,base+'run.py') and sha(run)==m['script_sha256']==proof['script_sha256']
 tree=ast.parse(run)
 value=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='BLOB')
 payload=json.loads(zlib.decompress(base64.b64decode(value)))
 assert payload['spec']['source_hashes']==m['source_hashes']==proof['source_hashes']
 for path,digest in m['source_hashes'].items():
  raw=blob(sub,path);assert sha(raw)==digest and payload['files'][path].encode()==raw
  if path.endswith('.py'):ast.parse(raw)
 for entry in m['inputs']:assert sha(blob(sub,entry['ref']))==entry['sha256'],entry['ref']
 for output in m['outputs']:
  raw=blob(PIN,output['path']);assert sha(raw)==output['sha256'] and len(raw)==output['bytes']
 result_raw=blob(PIN,proof['result_path']);assert sha(result_raw)==proof['result_sha256']
 result=json.loads(result_raw);assert result['all_pass'] and result['source_hashes']==m['source_hashes'] and result['official_split']=='train'
 if job.startswith('c4-source-records'):
  assert result['status']=='COMPLETE_C4_SOURCE_RECORDS'
  assert result['coverage']==dict(expected_records=48,observed_records=48,valid_records=48,missing=[],status='COMPLETE')
  assert result['new_restoration_calls']==result['new_separation_calls']==0 and not result['scientific_gate']
  assert result['source_tests_run']==4 and result['source_test_failures']==0
  folder=base+'collected/c4-source-records/'
  for name,key in [('records.jsonl','records_sha256'),('endpoints.json','endpoints_sha256')]:assert sha(blob(PIN,folder+name))==result[key]
  records=[json.loads(line) for line in blob(PIN,folder+'records.jsonl').splitlines()]
  assert len(records)==48 and all(r['status']=='VALID' and r['evaluated_frames']==1320960 and r['evaluator_binding']==result['evaluator_binding'] for r in records)
  assert {r['source_id'] for r in records}==set(result['source_ids'])
  assert len({(r['arm'],r['stream'],r['aligned'],r['region']) for r in records})==48
  for arm,parity in result['raw_mixture_parity'].items():
   assert arm in ['C','X'] and parity['all_pass'] and parity['rows']==3 and not parity['failures']
   assert set(parity['maximum_absolute_difference'].values())=={0.0}
  scope={k:result[k] for k in ['source_ids','coverage','new_restoration_calls','new_separation_calls','limitations','evaluator_binding']}
  scope.update(raw_mixture_parity_rows=6,independent_C3_source_record_verification=False)
 else:
  assert result['status']=='COMPLETE_C4_SONICMASTER_CLI' and result['arm']=='SM0'
  assert result['expected_source_ids']==['1430325','1622914'] and len(result['rows'])==2
  assert result['metric_calls']==result['training_steps']==0 and not result['quality_selection']
  assert result['author_benchmark_reproduction']==result['adapter_waveform_parity']=='NOT_VALIDATED' and not result['author_environment_reproduced']
  for row in result['rows']:
   assert row['passed'] and row['exit_code']==0 and row['output_exists']
   assert row['observation']['source_unchanged'] and row['output']['length_policy_pass']
   assert row['output']['subtype']=='PCM_16' and not row['output']['exact_input_length']
   obs=obj(PIN,base+'collected/c4-sonicmaster-cli/'+row['source_id']+'-observation.json')
   assert obs==row['observation']
  scope={k:result[k] for k in ['arm','source_commit','expected_source_ids','metric_calls','training_steps','quality_selection','author_benchmark_reproduction','adapter_waveform_parity','author_environment_reproduced','scope']}
  scope['reported_output_metadata']=[dict(source_id=r['source_id'],**r['output']) for r in result['rows']]
  scope['output_waveform_bytes_read_by_C1']=False
 state,status=exact_ref_before_submit(m['account'],m['kernel_ref']);assert state=='COMPLETE'
 meta=metadata(authenticate(m['account']),'kernel',m['kernel_ref'])
 assert meta['private'] and meta['version']==1 and meta['source_sha256']==m['script_sha256']
 intakes.append(dict(job=job,proof_path=proof_path,proof_sha256=sha(blob(PIN,proof_path)),submission_commit=sub,run_sha256=sha(run),input_hashes_verified=len(m['inputs']),source_bytes_verified=len(m['source_hashes']),outputs_verified=len(m['outputs']),result_path=proof['result_path'],result_sha256=sha(result_raw),remote=meta,exact_ref_proof=status,scope=scope))
 print(json.dumps(dict(job=job,inputs=len(m['inputs']),outputs=len(m['outputs']),remote='COMPLETE_PRIVATE_V1')),flush=True)
receipt=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_C4_TWO_SOURCE_AND_SM0_SCOPED_INTAKE',C4_commit=PIN,intakes=intakes,local_scientific_compute=False,local_audio_reads=0,submissions=0,lane_merged=False,full_harness_admission=False,baseline_FREEZE=False,review_script_sha256=sha(Path(__file__).read_bytes()))
out=ROOT/'outputs/v32/provenance/c4_two_source_sm0_intake.json'
with out.open('x') as f:f.write(json.dumps(receipt,indent=2)+'\n')
print(out.relative_to(ROOT))
