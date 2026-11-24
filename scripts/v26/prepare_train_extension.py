"""Lock an approved TRAIN sampling frame and package C staging; metadata only."""
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path
import argparse,ast,base64,csv,hashlib,json,re,subprocess,zlib

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert not Path('STOP').exists() and not Path('../../STOP').exists()
assert json.loads(Path('outputs/v26/provenance/train_pool_extension_approval.json').read_text())['authorized']
parser=argparse.ArgumentParser();parser.add_argument('--batch',type=int,choices=[1,2],default=1);args=parser.parse_args()
batch=args.batch;tag='' if batch==1 else '_b2';jobtag='' if batch==1 else '-b2'
out=Path('outputs/v26/cohorts')/('train_pool_extension'+tag+'.json');assert not out.exists()
parent=Path('outputs/v26/cohorts/train_pool_extension.json') if batch==2 else None
if parent:
    assert subprocess.check_output(['git','show','HEAD:'+str(parent)])==parent.read_bytes()
    parent_frame=json.loads(parent.read_text())
    assert sha(parent)=='861b48a699a58790e964244383217b2e997d78f2b65edc9359e9104f6092afe8'
old=Path('outputs/v25/cohorts/train_pool.json');pool=json.loads(old.read_text());excluded=set(pool['excluded_source_ids'])|set(pool['source_ids']);pins=[dict(path=str(old),sha256=sha(old))]
def visit(x):
    if isinstance(x,dict):
        for k,v in x.items():
            if k in ['source_id','original_id'] and isinstance(v,(str,int)):excluded.add(str(v))
            elif k in ['source_ids','excluded_source_ids','calibration_sources','protected_reserve_sources','eligible_sources','sources'] and isinstance(v,list):excluded.update(str(i) for i in v if isinstance(i,(str,int)))
            elif k in ['item_id','id'] and isinstance(v,str) and re.fullmatch(r'\d+_deg\d+',v):excluded.add(v.split('_deg')[0])
            else:visit(v)
    elif isinstance(x,list):
        for v in x:visit(v)
for p in sorted(Path('outputs').glob('v2*/cohorts/*.json')):
    visit(json.loads(p.read_text()));pins.append(dict(path=str(p),sha256=sha(p)))
for p in [Path('outputs/v25/RUN_REGISTRY.csv'),*sorted(Path('outputs/v25/RUN_REGISTRY.parts').glob('*.csv')),*sorted(Path('registry').glob('*.jsonl'))]:
    with p.open() as f:
        rows=csv.DictReader(f) if p.suffix=='.csv' else (json.loads(l) for l in f if l.strip())
        for row in rows:
            visit(row)
            if row.get('other_params_json'):visit(json.loads(row['other_params_json']))
    pins.append(dict(path=str(p),sha256=sha(p)))
meta=Path('../sonicmaster-kaggle/.qa/sonic-metadata');receipt=json.loads((meta/'receipt.json').read_text())
assert sha(meta/'receipt.json')==pool['metadata_receipt_sha256']
assert receipt['revision']==pool['dataset_revision']=='04cc0dd51ff748b41373308d9ee152796c840233'
by=defaultdict(list);splits=defaultdict(set);index=0
for pin in receipt['files']:
    p=meta/pin['path'];assert sha(p)==pin['sha256']
    for ordinal,line in enumerate(p.read_text().splitlines()):
        raw=json.loads(line);m=raw['meta'];m=json.loads(m) if isinstance(m,str) else m;sid=str(m['source_id']);splits[sid].add(m['split'])
        r=dict(id=str(raw['id']),source_id=sid,official_split=m['split'],global_index=index,shard='data/'+p.stem+'.parquet',ordinal=ordinal,prompt=m['prompt'],alt_prompt=m['alt_prompt'],group='+'.join(sorted(m['degradations'])),specifics=m['degradations_specifics'],clip_start=m['clip_start'],clip_end=m['clip_end'],input_sr=raw['input_sr'],gt_sr=raw['gt_sr']);index+=1
        if m['split']=='train' and sid not in excluded:by[sid].append(r)
assert all(len(s)==1 for s in splits.values())
eligible={s:rs for s,rs in by.items() if len(rs)==7 and all(r['clip_end']-r['clip_start']==30 and r['input_sr']==r['gt_sr']==44100 for r in rs)}
rank=lambda s:hashlib.sha256(('20261117:'+s).encode()).hexdigest()
ordered=sorted(eligible,key=rank);selected=ordered[:512];assert len(selected)==512
if parent:
    remaining=[s for s in parent_frame['full_eligible_order'] if s not in excluded]
    assert selected==remaining[:512] and not set(selected).intersection(parent_frame['source_ids'])
rows=[r for s in selected for r in sorted(eligible[s],key=lambda r:r['id'])]
for r in rows:r['metadata_row_sha256']=hashlib.sha256(json.dumps(r,sort_keys=True,separators=(',',':')).encode()).hexdigest()
payload=dict(status='LOCKED_APPROVED_TRAIN_SAMPLING_FRAME_NOT_EXPERIMENTAL_COHORT',utc=datetime.now(timezone.utc).isoformat(),dataset=pool['dataset'],dataset_revision=pool['dataset_revision'],seed=20261117,selection='SHA256(20261117:<source_id>) rank; first512; C-only frozen T6 labeling before cohort allocation',source_ids=selected,rows=rows,eligible_sources=len(eligible),full_eligible_order=ordered,excluded_source_ids=sorted(excluded),input_pins=pins,metadata_receipt_sha256=sha(meta/'receipt.json'),approval_sha256=sha('outputs/v26/provenance/train_pool_extension_approval.json'),old_pool_unchanged=True,audio_accessed=False,metric_calls=0)
if parent:payload.update(batch=2,parent_frame_sha256=sha(parent),selection='Next512 in frozen batch1 full_eligible_order after refreshed exclusions; no restoration scores')
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+'\n')
# Stage on accounts whose HF transport already succeeded; reserve lquang CPU for Phase A.
# Four separate 128-source packages use the unchanged audited staging worker.
worker=Path('scripts/v25/train_stage_worker.py').read_text();ast.parse(worker)
for part,account in enumerate(['aajayagh' if batch==1 else 'lquangnhtt']*4):
    source_ids=selected[part*128:(part+1)*128];items=[next(r for r in rows if r['source_id']==sid) for sid in source_ids]
    job=f'v26-train-c{jobtag}-p{part}-r1';ref=account+'/sc203-'+job;folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    spec=dict(dataset_revision=payload['dataset_revision'],items=items,pool_sha256=sha(out),max_transfer_bytes=6_000_000_000)
    b=base64.b64encode(zlib.compress(json.dumps(dict(spec=spec,worker=worker)).encode(),9)).decode()
    code='import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+b+'"\nif __name__=="__main__":\n    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n    Path("train_stage_worker.py").write_text(b["worker"])\n    sys.path.insert(0,str(Path.cwd()))\n    from train_stage_worker import main\n    main(b["spec"])\n';ast.parse(code);(folder/'run.py').write_text(code)
    m=dict(account=account,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),inputs=[dict(ref=str(out),sha256=sha(out)),dict(ref='docs/v26/prereg/TRAIN_POOL_EXTENSION.md',sha256=sha('docs/v26/prereg/TRAIN_POOL_EXTENSION.md'))],source_hashes={'train_stage_worker.py':hashlib.sha256(worker.encode()).hexdigest()},script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=7200,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),result_path='train-stage/result.json',collect_roots=['train-stage'],source_ids=source_ids,new_inference_calls=0)
    if parent:
        note=Path('docs/v26/prereg/TRAIN_POOL_EXTENSION_B2.md')
        m['inputs'].append(dict(ref=str(note),sha256=sha(note)))
    metadata=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,enable_gpu=False,enable_internet=True,dataset_sources=[],kernel_sources=[])
    for n,d in [('manifest.json',m),('kernel-metadata.json',metadata)]:(folder/n).write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(dict(pool=str(out),sha256=sha(out),sources=len(selected),eligible=len(eligible),packages=4,submitted=False,local_compute=0)))
