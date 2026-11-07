"""Local, read-only v11 startup audit; new receipts only."""
import datetime as dt, hashlib, json, os, pathlib, re, subprocess, sys, time
P=pathlib.Path; ROOT=P.cwd(); V8=P('outputs/v8_20261107T051659Z')
def sha(p):
 h=hashlib.sha256()
 with P(p).open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def write(p,x):
 with P(p).open('x') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
def main(prompt):
 assert not P('STOP').exists()
 utc=dt.datetime.now(dt.timezone.utc);stamp=utc.strftime('%Y%m%dT%H%M%SZ');out=P('outputs/v11_'+stamp);out.mkdir()
 text=P(prompt).read_text();block=text.split('> ```')[1];block='\n'.join(re.sub(r'^> ?', '', l) for l in block.strip('\n').splitlines())
 flags={line.split(':')[0]:line.split(':',1)[1].strip()=='ĐỒNG Ý' for line in block.splitlines() if line.startswith('XAC_NHAN')}
 write(out/'launch-audit.json',{'utc':utc.isoformat(),'pid':os.getpid(),'script':'scripts/v11/audit_start.py','script_sha256_at_launch':sha(__file__),'device':'cpu','estimated_wall_s':180})
 gate={'utc':utc.isoformat(),'confirmation_block_verbatim':block,'confirmation_results':flags,'route':'B-offline → P-pilot CPU → P4 → P6 → P7 → Z','kaggle_api_allowed':False,'gpu_allowed':False,'gate_amendment':'PROPOSED only','prompt_sha256':sha(prompt),'output':str(out)}
 write(out/f'overnight-gate-{stamp}.json',gate)
 head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();branch=subprocess.check_output(['git','branch','--show-current'],text=True).strip()
 ancestor=subprocess.run(['git','merge-base','--is-ancestor','4c90e99','HEAD']).returncode==0
 ps=subprocess.check_output(['ps','-axo','pid=,etime=,comm=,args='],text=True)
 processes=[]
 for line in ps.splitlines():
  if re.search(r'\b(python\S*|bash|sh)\s+(?:\S*/)?(?:scripts/(?:v5|v7b|v8)/|[^ ]*(?:continue_r2|continue_analysis|recover_input_upload|resume_after_upload|fetch_inputs)\.py)',line):
   parts=line.split(None,3); processes.append({'pid':parts[0],'elapsed':parts[1],'script_names':re.findall(r'[\w-]+\.py',line)})
 previous=json.loads((V8/'reconcile-readonly-20261107T131115Z.json').read_text());assert sha(V8/'reconcile-readonly-20261107T131115Z.json')=='fdf0725b986388e386eb71b91926ce9d3519b97792627f8000674f3dd96bb455'
 report={'utc':utc.isoformat(),'head':head,'branch':branch,'ancestor_4c90e99':ancestor,'stop_absent':True,'processes':processes,'locks':{},'shards':{},'mismatches':[]}
 for name,old in previous['locks'].items():
  f=V8/name;d=json.loads(f.read_text());checks={p:sha(p)==h for p,h in d['files'].items()};report['locks'][name]={'sha256':sha(f),'matches_previous':sha(f)==old['sha256'],'dependencies':checks}
  if not all(checks.values()) or sha(f)!=old['sha256']:report['mismatches'].append(name)
 for i in (1,2):
  folder=V8/f'dataset-s{i}';archive=folder/'payload/SC203_v8_inputs.bin';build=json.loads((folder/'build.json').read_text());intent=json.loads((folder/'upload-intent.json').read_text());h=sha(archive)
  verification=json.loads((V8/f'inputs/verification-s{i}.json').read_text());bad=[]
  for p,expected in verification['files'].items():
   if sha(V8/'inputs'/p)!=expected:bad.append(p)
  report['shards'][str(i)]={'archive':str(archive),'bytes':archive.stat().st_size,'sha256':h,'archive_matches':h==build['sha256']==previous['inputs']['shards'][str(i)]['archive_sha256'],'build_matches_intent':sha(folder/'build.json')==intent['build_sha256'],'flac_checked':len(verification['files']),'mismatches':bad,'upload_receipt_exists':(folder/'upload.json').exists(),'verified_receipt_exists':(folder/'verified.json').exists()}
  if bad or not report['shards'][str(i)]['archive_matches'] or not report['shards'][str(i)]['build_matches_intent']:report['mismatches'].append('shard'+str(i))
 report['ledger']={**json.loads((V8/'budget-ledger.json').read_text()),'sha256':sha(V8/'budget-ledger.json'),'effective_cap':36,'effective_gate':34,'new_gpu_hours':0}
 report['submission_intents']=[str(p) for p in V8.rglob('submission-intent.json')]
 report['audio_receipts_count']=len(list((V8/'inputs/audio').glob('*/audio.json')))
 report['remote_state']='chưa xác minh; không gọi API';report['wall_s']=time.time()-utc.timestamp()
 write(out/f'a0-audit-{stamp}.json',report)
 write(out/'status.json',{'phase':'A0_complete','state':'running','utc':dt.datetime.now(dt.timezone.utc).isoformat(),'t4_hours':report['ledger']['charged_t4_hours'],'cpu_hours':report['wall_s']/3600,'next':'W; B-offline; Phase L','output':str(out)})
 print(json.dumps({'output':str(out),'processes':processes,'mismatches':report['mismatches'],'flac_checked':sum(s['flac_checked'] for s in report['shards'].values()),'wall_s':report['wall_s']}))
 assert ancestor and branch=='research-v5-panel' and not processes and not report['mismatches']
if __name__=='__main__':main(sys.argv[1])
