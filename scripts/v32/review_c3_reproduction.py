"""C1 metadata-only verification of the existing C3 H5 source replay."""
from pathlib import Path
from datetime import datetime,timezone
import ast,base64,gzip,hashlib,json,shutil,subprocess,sys
sys.path[:0]=['scripts/v25','scripts/v24']
from account_pool import c1_guard,metadata
from dispatch_io import exact_ref_before_submit
from kaggle_access import authenticate
c1_guard();assert shutil.disk_usage('.').free>=50e9
PIN='bb7cd2b05afcd0cec66efd87995ebdc68a5c957c';SOURCE='0312f24e0a1d0192b0995553d70daed64072c0e3'
def blob(pin,path):return subprocess.check_output(['git','show',pin+':'+path])
def obj(pin,path):return json.loads(blob(pin,path))
def sha(b):return hashlib.sha256(b).hexdigest()
proof_path='outputs/lanes/c3/provenance/reproduction_verified.json';proof=obj(PIN,proof_path)
base='outputs/lanes/c3/jobs/'+proof['job']+'/';m=obj(PIN,base+'manifest.json');sub=proof['submission_commit']
assert m['status']=='COMPLETE' and m['submission_commit']==sub
run=blob(PIN,base+'run.py');assert run==blob(sub,base+'run.py') and sha(run)==m['script_sha256']
tree=ast.parse(run);functions={n.name:ast.dump(n) for n in tree.body if isinstance(n,ast.FunctionDef)}
for path,digest in m['source_hashes'].items():
 raw=blob(sub,path);assert sha(raw)==digest
 t=ast.parse(raw)
 if path.startswith('src/'):
  for n in t.body:
   if isinstance(n,ast.FunctionDef):assert functions.get(n.name)==ast.dump(n)
for entry in m['inputs']:assert sha(blob(sub,entry['ref']))==entry['sha256']
for row in m['outputs']:
 raw=blob(PIN,row['path']);assert sha(raw)==row['sha256'] and len(raw)==row['bytes']
result_raw=blob(PIN,proof['result_path']);assert sha(result_raw)==proof['result_sha256'];result=json.loads(result_raw)
assignment=next(n for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='payload_bytes')
payload_raw=gzip.decompress(base64.b85decode(ast.literal_eval(assignment.value.args[0].args[0])))
assertion=next(n for n in tree.body if isinstance(n,ast.Assert) and 'payload_bytes' in ast.unparse(n));assert sha(payload_raw)==ast.literal_eval(assertion.test.comparators[0])
payload=json.loads(payload_raw)
original='outputs/v25/jobs/v30-h5-holm-r1/run.py';expected=Path('outputs/v25/jobs/v30-h5-holm-r1/collected/h5-holm/result.json')
assert payload['original_source'].encode()==blob(SOURCE,original)==Path(original).read_bytes()
assert payload['expected_result']==json.loads(expected.read_bytes())
assert payload['original_source_commit']==SOURCE and sha(payload['original_source'].encode())==payload['script_sha256']
assert result['status']=='COMPLETE_C3_RECEIPT_REPLAY' and result['compute_location']=='Kaggle'
assert result['unchanged_original_source'] and result['clone_clean_before_run'] and result['clone_from_transported_source_snapshot']
assert not result['full_private_github_repository_cloned'] and not result['root_readme_reproduction_certified'] and not result['independent_statistical_implementation']
assert all(result['scientific_field_checks'].values()) and result['scientific_field_checks']==proof['scientific_field_checks']
for entry in result['artifact_checks']:
 raw=blob(PIN,base+'collected/c3-reproduction/'+entry['path'])
 assert raw==(expected.parent/entry['path']).read_bytes() and sha(raw)==entry['sha256']==entry['expected_sha256'] and entry['exact_match']
state,status=exact_ref_before_submit(m['account'],m['kernel_ref']);assert state=='COMPLETE'
remote=metadata(authenticate(m['account']),'kernel',m['kernel_ref']);assert remote['private'] and remote['version']==1 and remote['source_sha256']==m['script_sha256']
receipt=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_C3_H5_SOURCE_SNAPSHOT_REPLAY_INTAKE',C3_commit=PIN,proof_path=proof_path,proof_sha256=sha(blob(PIN,proof_path)),submission_commit=sub,run_sha256=sha(run),inputs_verified=len(m['inputs']),outputs_verified=len(m['outputs']),payload_sha256=sha(payload_raw),original_source_commit=SOURCE,original_script_sha256=payload['script_sha256'],result_path=proof['result_path'],result_sha256=sha(result_raw),artifact_checks=result['artifact_checks'],scientific_field_checks=result['scientific_field_checks'],remote=remote,exact_ref_proof=status,local_scientific_compute=False,full_private_repository_reproduction=False,root_readme_route_executed=False,independent_statistical_implementation=False,lane_merged=False,submissions=0,review_script_sha256=sha(Path(__file__).read_bytes()))
out=Path('outputs/v32/provenance/c3_reproduction_intake.json')
with out.open('x') as f:f.write(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(dict(path=str(out),inputs=receipt['inputs_verified'],outputs=receipt['outputs_verified'],fields=len(receipt['scientific_field_checks']))))
