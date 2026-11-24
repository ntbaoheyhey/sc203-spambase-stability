"""Lock an archived TRAIN microscope cohort and package pinned CPU scoring."""
import ast,base64,hashlib,json,subprocess,sys,zlib
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path

sys.path.insert(0,'scripts/v25')
from prepare_t0 import unpack

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rank(value):return hashlib.sha256(('20261117:'+value).encode()).hexdigest()
def family(group):return 'Combined' if '+' in group else group

def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp=Path('outputs/v26/cohorts/k4_train16.json');assert not cp.exists(),'Never overwrite locked cohort'
    paths={k:Path(v) for k,v in dict(routing='outputs/v25/provenance/w5_routing.json',bindings='outputs/v25/provenance/w5_asset_bindings_v2.json',domains='outputs/v25/provenance/w5_domains.json',inventory='outputs/v25/cohorts/w5_inventory.json').items()}
    data={k:json.loads(p.read_text()) for k,p in paths.items()}
    route=data['routing']['owners']['lquangnhtt'];forbidden=set(data['inventory']['protected_reserve_sources']+data['inventory']['calibration_sources'])
    assert not data['routing']['reserve_accessed'] and not data['routing']['sharing_changes']
    candidates={}
    for row in route['items']:
        sid=row['source_id'];original=data['bindings']['cohorts'][row['cohort']][row['item_id']]
        domain=data['domains']['cohorts'][row['cohort']]['sources'][sid]
        if sid in forbidden or domain['domain'] not in ['vocal','no_vocal']:continue
        if any(p['access']!='owner_local' for p in row['arms'].values()):continue
        assert original['official_split']==row['official_split']=='train'
        entry=dict(item_id=row['item_id'],id=row['item_id'],source_id=sid,official_split='train',cohort=row['cohort'],domain=domain['domain'],vocal_class=domain['domain'],input_group=original['input_group'],group=family(original['input_group']),specifics=original['specifics'],arms={})
        for arm,pin in row['arms'].items():
            chosen=route['native_pins'][pin['pin_id']]
            assert chosen['sha256']==pin['sha256']==original['arms'][arm]['sha256']
            assert chosen['source_ref'].startswith('lquangnhtt/sc203-') and chosen['source_id']==sid
            entry['arms'][arm]=chosen
        assert set(entry['arms'])=={'C','X','V','Cv','S'}
        assert domain['clean_sha256']==entry['arms']['C']['sha256']
        candidates.setdefault(sid,[]).append(entry)
    selected=[]
    for domain in ['vocal','no_vocal']:
        ids=sorted([s for s,rs in candidates.items() if rs[0]['domain']==domain],key=rank)
        assert len(ids)>=8;selected.extend(ids[:8])
    selected=sorted(selected,key=rank)
    quotas=dict(Amplitude=3,Dynamics=3,EQ=3,Reverb=3,Stereo=2,Combined=2)
    def assign(index,remaining):
        if index==len(selected):return [] if not any(remaining.values()) else None
        rows=sorted(candidates[selected[index]],key=lambda r:(-remaining[r['group']],rank(r['item_id'])))
        for row in rows:
            g=row['group']
            if not remaining[g]:continue
            new=dict(remaining);new[g]-=1;tail=assign(index+1,new)
            if tail is not None:return [row]+tail
        return None
    entries=assign(0,quotas);assert entries is not None,'No balanced assignment; no metrics permitted'
    assert Counter(r['group'] for r in entries)==quotas
    assert Counter(r['domain'] for r in entries)==dict(vocal=8,no_vocal=8)
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    cohort=dict(status='LOCKED_ARCHIVED_TRAIN_K4_DISCOVERY',utc=datetime.now(timezone.utc).isoformat(),seed=20261117,source_ids=selected,entries=entries,forbidden_sources=sorted(forbidden),input_pins=[dict(ref=str(p),sha256=sha(p)) for p in paths.values()],selection='First8/domain by SHA256(20261117:source_id); metadata-only quota assignment; one variant/source',new_inference=False,fresh_replication=False,metric_calls=0)
    cp.write_text(json.dumps(cohort,indent=2)+'\n')
    old=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    files={k:v for k,v in old['files'].items() if k!='t0_score_worker.py'}
    for name,path in {'k4_worker.py':'scripts/v26/k4_worker.py','k4_contract.py':'scripts/v26/k4_contract.py','test_k4.py':'tests/v26/test_k4.py','segments.py':'src/v25/toolkit/segments.py','align.py':'src/v25/toolkit/align.py'}.items():files[name]=Path(path).read_text()
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    for part in range(4):
        block=entries[part::4];job=f'v26-k4-p{part}-r1';ref='lquangnhtt/sc203-'+job;folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
        spec=dict(old['spec'],job=job,account='lquangnhtt',kernel_ref=ref,code_commit=commit,part=part,entries=block,cohort_sha256=sha(cp),forbidden_sources=sorted(forbidden),source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
        blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
        code='import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\n'
        code+="if __name__=='__main__':\n    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n    for n,s in b['files'].items():\n        p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)\n    sys.path.insert(0,str(Path.cwd()))\n    from offline_bootstrap_worker import main as bootstrap\n    bootstrap(b['spec']['offline_bootstrap'])\n    from stage_metric_cache import main as stage\n    stage(b['spec'])\n    from k4_worker import main\n    main(b['spec'])\n"
        ast.parse(code);(folder/'run.py').write_text(code)
        refs={p['source_ref'] for r in block for p in r['arms'].values()};refs.add('lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110')
        meta=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'],kernel_sources=sorted(refs))
        manifest=dict(account='lquangnhtt',kernel_ref=ref,code_commit=commit,inputs=[dict(ref=str(p),sha256=sha(p)) for p in [cp,Path('docs/v26/prereg/K4.md'),Path('docs/v26/learn/K4.md'),*paths.values()]],source_hashes=spec['source_hashes'],script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=43200,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),result_path='k4/result.json',collect_roots=['k4','runtime-lock.json'],source_ids=[r['source_id'] for r in block],new_inference_calls=0)
        for n,d in [('kernel-metadata.json',meta),('manifest.json',manifest)]:(folder/n).write_text(json.dumps(d,indent=2)+'\n')
    print(json.dumps(dict(sources=16,domains=dict(Counter(r['domain'] for r in entries)),groups=quotas,cohort_sha256=sha(cp),packages=4,submitted=False)))

if __name__=='__main__':main()
