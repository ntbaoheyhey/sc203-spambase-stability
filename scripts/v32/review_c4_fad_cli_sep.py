"""C1 read-only hash/AST review of C4-012; never run numerical code locally."""
from pathlib import Path
from datetime import datetime,timezone
import ast,base64,hashlib,json,shutil,subprocess,sys,zlib
sys.path[:0]=['scripts/v25','scripts/v24']
from account_pool import c1_guard,metadata
from dispatch_io import exact_ref_before_submit
from kaggle_access import authenticate
c1_guard();assert shutil.disk_usage('.').free>=50e9
PIN='b6799dd33cad11727fbeda6654a580422fbed05c';cache={}
def blob(pin,path):
 key=pin,path
 if key not in cache:cache[key]=subprocess.check_output(['git','show',pin+':'+path])
 return cache[key]
def obj(pin,path):return json.loads(blob(pin,path))
def sha(b):return hashlib.sha256(b).hexdigest()
def unpack(raw):
 t=ast.parse(raw);v=next(ast.literal_eval(n.value) for n in t.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='BLOB')
 return json.loads(zlib.decompress(base64.b64decode(v)))
subprocess.run(['git','merge-base','--is-ancestor',PIN,'origin/lane/c4-baselines'],check=True)
intakes=[]
for job in ['c4-fad-parity-r1','c4-sm5-cli-r1','c4-sep-bsr-smoke-r3']:
 proof_path='outputs/lanes/c4/provenance/'+job+'_verified.json';proof=obj(PIN,proof_path)
 base='outputs/lanes/c4/jobs/'+job+'/';m=obj(PIN,base+'manifest.json');sub=proof['submission_commit']
 assert m['status']=='COMPLETE' and m['submission_commit']==sub and proof['all_pass'] and not m['new_test_compute']
 run=blob(PIN,base+'run.py');assert run==blob(sub,base+'run.py') and sha(run)==proof['script_sha256']==m['script_sha256']
 pkg=unpack(run);assert pkg['spec']['source_hashes']==m['source_hashes']==proof['source_hashes']
 for path,digest in m['source_hashes'].items():
  raw=blob(sub,path);assert sha(raw)==digest and pkg['files'][path].encode()==raw
  if path.endswith('.py'):ast.parse(raw)
 for pin in m['inputs']:assert sha(blob(sub,pin['ref']))==pin['sha256'],pin['ref']
 for row in m['outputs']:
  raw=blob(PIN,row['path']);assert sha(raw)==row['sha256'] and len(raw)==row['bytes']
 rr=blob(PIN,proof['result_path']);assert sha(rr)==proof['result_sha256'];r=json.loads(rr)
 assert r['all_pass'] and r['source_hashes']==m['source_hashes'] and r['official_split']=='train'
 if job=='c4-fad-parity-r1':
  assert r['status']=='COMPLETE_C4_FAD_PARITY' and r['source_count']==64 and r['embedding_dimension']==512
  assert len(r['comparisons'])==12 and len(r['controls'])==7 and all(r['controls'].values())
  assert r['audio_reads']==r['model_calls']==r['bootstrap_draws']==0 and not r['scientific_gate']
  assert r['absolute_tolerance']==1e-7 and r['relative_tolerance']==1e-6
  assert r['point_thread_policy']=='C1 original default; outside bootstrap thread limit'
  ref=pkg['spec']['reference'];old=Path(ref['source_package']).read_bytes();assert sha(old)==ref['source_package_sha256']
  original_pkg=unpack(old);original=Path('outputs/v25/jobs/v30-h1-aggregate-r1/collected')/ref['reference_path']
  assert sha(original.read_bytes())==r['reference_sha256']==ref['reference_sha256'];orig=json.loads(original.read_bytes())
  assert r['source_ids']==orig['source_ids']==ref['source_ids'] and r['evaluator_binding']==orig['evaluator_binding']
  bundle=json.loads(pkg['files']['src/lanes/c4/eval/c1_sources.json'])
  payload_raw=zlib.decompress(base64.b64decode(bundle['payload']))
  assert sha(payload_raw)==bundle['payload_sha256']
  sources=json.loads(payload_raw)
  assert set(sources)==set(bundle['files_sha256'])
  for path,source in sources.items():
   assert sha(source.encode())==bundle['files_sha256'][path],path
   if path.endswith('.py'):ast.parse(source)
  # distribution_fad.py extracts these definitions from the materialized bundle.
  # Parse and compare source only; never import or execute the numerical engine.
  c4_nodes={n.name:ast.dump(n) for n in ast.parse(sources['paired_metrics.py']).body if isinstance(n,ast.FunctionDef)}
  worker=ast.parse(pkg['files']['scripts/lanes/c4/fad_parity_worker.py'])
  calls=[n for n in ast.walk(worker) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='pinned_engine']
  assert len(calls)==1 and ast.dump(calls[0])==ast.dump(ast.parse("pinned_engine(Path('paired_metrics.py').read_text())",mode='eval').body)
  ast_proofs=[]
  for name in ['psd_sqrt','frechet_distance']:
   matches=[(p,ast.dump(n)) for p,src in original_pkg['files'].items() if p.endswith('.py') for n in ast.walk(ast.parse(src)) if isinstance(n,ast.FunctionDef) and n.name==name]
   assert matches and all(d==c4_nodes[name] for _,d in matches)
   ast_proofs.append(dict(function=name,ast_sha256=sha(c4_nodes[name].encode()),source_files=[p for p,_ in matches]))
  for row in r['comparisons']:
   assert row['passed'] and row['absolute_error']==0.0 and row['value']==row['reference']
   fad=orig['fad'][row['mode']]
   if row['kind']=='contrast':assert row['reference']==fad[row['name']]['mean']
   else:
    vals=[v['arm_points'][row['name']] for v in fad.values() if row['name'] in v['arm_points']]
    assert vals and all(v==row['reference'] for v in vals)
  part_pins={}
  for part in ref['parts']:
   folder=Path('outputs/v25/jobs')/part['kernel_ref'].split('/sc203-',1)[1]
   pm=json.loads((folder/'manifest.json').read_text());p=folder/'collected'/pm['result_path']
   assert sha(p.read_bytes())==part['sha256'];pr=json.loads(p.read_bytes())
   part_pins[part['kernel_ref']]={row['path']:row for row in pr['files']}
  assert len(part_pins)==16 and len(r['input_files'])==320
  for row in r['input_files']:
   pin=part_pins[row['part']][row['path']];assert pin['sha256']==row['sha256']
  scope=dict(point_comparisons=12,controls=7,source_count=64,embedding_dimension=512,original_function_AST_checks=ast_proofs,bundled_payload_sha256=sha(payload_raw),bundled_source_hashes_verified=len(sources),materialized_function_source='paired_metrics.py',score_part_hashes_checked=16,embedding_file_pins_checked=320,point_thread_policy=r['point_thread_policy'],absolute_tolerance=r['absolute_tolerance'],relative_tolerance=r['relative_tolerance'],audio_reads=0,model_calls=0,bootstrap_draws=0,independent_estimator=False,CLAP_generation_verified=False,CI_verified=False,scope=r['scope'])
 elif job=='c4-sm5-cli-r1':
  assert r['status']=='COMPLETE_C4_SONICMASTER_CLI' and r['arm']=='SM5' and r['source_commit']=='cdf43061f2474e54ec91bd0b4903eb3e5d15a229'
  assert r['expected_source_ids']==['1430325','1622914'] and len(r['rows'])==2
  assert r['metric_calls']==r['training_steps']==0 and not r['quality_selection']
  assert r['author_benchmark_reproduction']==r['adapter_waveform_parity']=='NOT_VALIDATED' and not r['author_environment_reproduced']
  for row in r['rows']:
   assert row['passed'] and row['exit_code']==0 and row['observation']['source_unchanged']
   assert row['output']['frames']==row['input_frames']==1323000 and row['output']['subtype']=='PCM_16' and row['output']['exact_input_length']
   assert row['observation']==obj(PIN,base+'collected/c4-sonicmaster-cli/'+row['source_id']+'-observation.json')
  scope=dict(arm=r['arm'],upstream_commit=r['source_commit'],source_ids=r['expected_source_ids'],reported_output_frames=1323000,reported_output_subtype='PCM_16',metric_calls=0,training_steps=0,quality_selection=False,author_benchmark_reproduction=False,adapter_waveform_parity=False,author_environment_reproduced=False)
 else:
  assert r['status']=='COMPLETE_C4_SEP_BSR_SMOKE' and len(r['rows'])==2
  assert {x['source_id'] for x in r['rows']}=={'1430325','1622914'}
  assert r['metric_calls']==r['training_steps']==0 and r['author_benchmark_reproduction']=='NOT_VALIDATED'
  assert r['separator']['native_vocal'] and r['separator']['name']=='htdemucs'
  for row in r['rows']:
   assert row['evaluated_frames']==1320960
   assert set(row['outputs'])=={'vocal_before','vocal_after','accompaniment','separator_identity','restored_mixture'}
   assert all(o['frames']==1320960 and o['sample_rate']==44100 and o['channels']==2 for o in row['outputs'].values())
  scope=dict(source_ids=[x['source_id'] for x in r['rows']],reported_support=1320960,metric_calls=0,training_steps=0,author_benchmark_reproduction=False,scope=r['scope'],retained_failed_refs=['c4-sep-bsr-smoke-r1','c4-sep-bsr-smoke-r2'])
 state,status=exact_ref_before_submit(m['account'],m['kernel_ref']);assert state=='COMPLETE'
 remote=metadata(authenticate(m['account']),'kernel',m['kernel_ref']);assert remote['private'] and remote['version']==1 and remote['source_sha256']==m['script_sha256']
 intakes.append(dict(job=job,proof_path=proof_path,proof_sha256=sha(blob(PIN,proof_path)),submission_commit=sub,run_sha256=sha(run),input_hashes_verified=len(m['inputs']),source_bytes_verified=len(m['source_hashes']),outputs_verified=len(m['outputs']),result_path=proof['result_path'],result_sha256=sha(rr),remote=remote,exact_ref_proof=status,scope=scope))
 print(json.dumps(dict(job=job,inputs=len(m['inputs']),outputs=len(m['outputs']),remote='COMPLETE_PRIVATE_V1')),flush=True)
receipt=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_C4_012_SCOPED_INTAKE',C4_commit=PIN,intakes=intakes,local_scientific_compute=False,local_audio_reads=0,submissions=0,lane_merged=False,full_harness_admission=False,baseline_FREEZE=False,review_script_sha256=sha(Path(__file__).read_bytes()))
out=Path('outputs/v32/provenance/c4_fad_cli_sep_intake.json')
with out.open('x') as f:f.write(json.dumps(receipt,indent=2)+'\n')
print(out)
