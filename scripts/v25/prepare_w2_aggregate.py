"""Package complete per-domain W2 shards, preserving their TRAIN calibration."""
import argparse
import ast
import base64
import csv
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from prepare_ear_pair import verified,sha
from prepare_t0 import unpack

LABEL_TO_CODES={
    'xband':['E6'],'mic':['E6'],'bright':['E6'],'dark':['E6'],'airy':['E6'],'boom':['E6'],
    'clarity':['E3','E6'],'mud':['E6'],'warm':['E6'],'vocal':['E6'],
    'punch':['E2'],'small':['E4'],'big':['E4'],'mix':['E4'],'real':['E4'],
    'volume':['E8'],'stereo':['E7'],'clip':[],'comp':[],
}


def main():
    p=argparse.ArgumentParser();p.add_argument('code',choices=[f'E{i}' for i in range(1,10)])
    p.add_argument('--domain',choices=['vocal','no_vocal'],action='append',required=True)
    args=p.parse_args();assert len(set(args.domain))==len(args.domain)
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    proof,tm,tr=verified('w2-w4-tests-r1','w2-w4-tests/result.json')
    assert tr['all_pass'] and tr['tests']==10
    assert tm['source_hashes']['w2_w4_stats.py']==sha('scripts/v25/w2_w4_stats.py')
    w1,_,wr=verified('w1-audio-aajayagh-r2','w1-audio/result.json')
    paths=[proof,w1,Path('outputs/v25/sample_192.csv'),Path('outputs/v25/repeats_16.csv')]
    refs=[];pins=[];validation={}
    for domain in sorted(args.domain):
        for part in range(8):
            name=f'w2-score-{args.code.lower()}-{domain.replace("_","")}-p{part}-r1'
            result,m,r=verified(name,'w2-score/result.json')
            assert m['account']=='aajayagh' and r['code']==args.code
            assert r['status']=='COMPLETE_W2_RAW_SCORES'
            table=[x for x in m['outputs']+m.get('remote_only_outputs',[])
                   if x['path'].endswith('/w2-score/per_ear.jsonl') or x['path']=='w2-score/per_ear.jsonl']
            assert len(table)==1 and table[0]['sha256']==r['per_ear_sha256']
            bundle=unpack(result.parents[2]/'run.py')
            assert set(bundle['spec']['validation_domains'])=={domain}
            v=bundle['spec']['validation_domains'][domain]
            if domain in validation:
                assert validation[domain]==v
            else:
                validation[domain]=v
            pins.append(dict(result_sha256=sha(result),table_sha256=r['per_ear_sha256']))
            refs.append(m['kernel_ref']);paths.append(result)
    sample_path,repeat_path=paths[2:4]
    with sample_path.open() as f:
        sample=list(csv.DictReader(f))
    with repeat_path.open() as f:
        repeats=list(csv.DictReader(f))
    assert all(t in LABEL_TO_CODES for row in sample for t in row['degradation_types'].split(';'))
    label='both' if len(args.domain)==2 else args.domain[0].replace('_','')
    owner='aajayagh';job=f'w2-aggregate-{args.code.lower()}-{label}-r1';ref=owner+'/sc203-v25-'+job
    files={n:Path(path).read_text() for n,path in {
        'w2_aggregate_worker.py':'scripts/v25/w2_aggregate_worker.py','w2_w4_stats.py':'scripts/v25/w2_w4_stats.py',
        'runlog.py':'src/v25/engine/runlog.py'}.items()}
    for name,source in files.items():
        ast.parse(source,filename=name)
    spec=dict(job=job,account=owner,kernel_ref=ref,code=args.code,
              code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
              sample=sample,repeats=repeats,sample_sha256=sha(sample_path),repeats_sha256=sha(repeat_path),
              pins=pins,validation_domains=validation,label_to_codes=LABEL_TO_CODES,
              label_mapping_scope='Conservative function correspondence; E5 click injection does not validate clipping; E8 gain does not validate compression',
              audio_hashes={r['item_id']:{a:pin['sha256'] for a,pin in r['arms'].items()} for r in wr['rows']},
              source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from w2_aggregate_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(source);assert len(source.encode())<1_000_000
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(source)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
                  is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=refs)
    manifest=dict(account=owner,kernel_ref=ref,code_commit=spec['code_commit'],
                  inputs=[dict(ref=str(path),sha256=sha(path)) for path in paths],source_hashes=spec['source_hashes'],
                  script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,
                  status='PREPARED',failure_cause=None,timeout_s=1800,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
                  result_path='w2-aggregate/result.json',collect_roots=['w2-aggregate'],code=args.code,domains=sorted(args.domain),
                  threshold_fitting=False,method_selection=False)
    for name,data in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:
        (folder/name).write_text(json.dumps(data,indent=2)+'\n')
    print(job,'PREPARED')


if __name__=='__main__':
    main()
