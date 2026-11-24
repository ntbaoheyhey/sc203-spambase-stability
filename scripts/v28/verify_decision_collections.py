"""Audit newly collected decision scorers; hashes and metadata only, no metrics."""
import csv, hashlib, json, re, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path
sys.path[:0] = ['scripts/v25','scripts/v24','scripts/v28']
from prepare_t0 import unpack
from decision_parity_acceptance import accepted_parity

def read(p): return json.loads(Path(p).read_text())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pins(root, rows):
    for pin in rows:
        p=root/pin['path'];assert sha(p)==pin['sha256']
        if 'bytes' in pin:assert p.stat().st_size==pin['bytes']

def verify(path, authority):
    m=read(path);folder=path.parent;b=unpack(folder/'run.py');s=b['spec'];item=s['item']
    assert item in ['k1plus','k5','k2','k3'] and s['scoring_profile']=='decision'
    assert m['status']=='COMPLETE' and m['end_utc']
    assert sha(folder/'run.py')==m['script_sha256']
    launch=subprocess.check_output(['git','show',m['submission_commit']+':'+str(folder/'run.py')])
    assert hashlib.sha256(launch).hexdigest()==m['script_sha256']
    assert s['source_hashes']==m['source_hashes']
    for name,source in b['files'].items():assert hashlib.sha256(source.encode()).hexdigest()==m['source_hashes'][name]
    assert {k:m['source_hashes'][k] for k in authority['decision_score_source_hashes']}==authority['decision_score_source_hashes']
    for pin in m['inputs']:
        if Path(pin['ref']).exists() and sha(pin['ref'])==pin['sha256']:continue
        prior=subprocess.check_output(['git','show',m['submission_commit']+':'+pin['ref']])
        assert hashlib.sha256(prior).hexdigest()==pin['sha256'],pin['ref']
    pins(Path('.'),m['outputs'])
    cohort_path=Path(f'outputs/v26/cohorts/{item}_train64.json');cohort=read(cohort_path)
    assert sha(cohort_path)==s['cohort_sha256']
    if s['phase'].startswith('scale-p'):
        match=re.search(r'-scale-p(\d+)-p(\d+)-',folder.name);block,part=map(int,match.groups())
        expected=cohort['source_ids'][16+16*block:32+16*block][part::4]
    else:expected=cohort['pilot_source_ids'][s['part']::4]
    assert s['source_ids']==m['source_ids']==expected and len(expected)==4
    assert [e['source_id'] for e in s['entries']]==expected
    rp=folder/'collected'/m['result_path'];r=read(rp);pins(rp.parent,r['files'])
    assert r['source_ids']==expected and r['cohort_sha256']==sha(cohort_path)
    roots=[rp.parent]
    if 'supports' in r:
        assert read(rp.parent/'fixtures.json')==dict(tests=7,all_pass=True)
        roots=[]
        for support in r['supports']:
            p=rp.parent/support['result_path'];assert sha(p)==support['sha256'];roots.append(p.parent)
        if r.get('preserved_common'):
            assert item=='k3' and s['part']==0 and r['preserved_common']==s['preserved_common']
            assert {p.name for p in roots}=={'full'} and r['preserved_common']['recompute'] is False
    reports=[];incoming={}
    for root in roots:
        sr=read(root/'result.json');runtime=read(root/'runtime.json');pins(root,sr['files'])
        assert sr['scoring_profile']=='decision' and sr['source_ids']==expected and sr['arms']==s['arms']
        assert sr['official_split']=='train' and sr['fresh_test_accessed'] is False and sr['new_inference_calls']==0
        assert sr['evaluator_binding']==runtime['binding']==authority['evaluator_binding']
        assert runtime['source_hashes']==m['source_hashes'] and runtime['device']=='cpu' and runtime['dtype']=='float32'
        regions=['head','tail','whole']+(['last3'] if item=='k3' else [])
        wanted={(sid,a,z,g) for sid in expected for a in s['arms'] for z in [False,True] for g in regions}
        seen=set();emb=set();dims=set();valid_na=[]
        for p in (root/'rows').glob('*.jsonl'):
            for line in p.read_text().splitlines():
                v=json.loads(line);key=(v['source_id'],v['arm'],v['aligned'],v['region'])
                assert key in wanted and key not in seen and v['support_id']==sr['support_id'];seen.add(key)
                assert all(v.get(k) is not None for k in ['pq','mel_ssim','kl','stereo_abs_error'])
                if v.get('visqol') is None:
                    assert item=='k3' and v['region']=='last3'
                    assert 0 < v['support']['frames'] < 3*44100
                    assert v['metric_status']['visqol']=='NA_below_3s'
                    valid_na.append(dict(source_id=v['source_id'],arm=v['arm'],aligned=v['aligned'],
                        region=v['region'],metric='visqol',frames=v['support']['frames'],reason='NA_below_3s'))
        assert seen==wanted
        for p in (root/'embeddings').glob('*.jsonl'):
            for line in p.read_text().splitlines():
                v=json.loads(line)
                if v['region']!='whole':continue
                key=(v['source_id'],v['arm'],v['aligned'],'whole')
                assert key in wanted and key not in emb and v['support_id']==sr['support_id'];emb.add(key)
                assert isinstance(v['embedding'],list) and v['embedding'] and None not in v['embedding'];dims.add(len(v['embedding']))
        assert emb=={k for k in wanted if k[-1]=='whole'} and len(dims)==1
        with (root/'RUN_REGISTRY.csv').open() as f:rows=list(csv.DictReader(f))
        assert len(rows)==len(expected)*len(s['arms'])
        for row in rows:
            assert row['run_id'] not in incoming;incoming[row['run_id']]=row
            params=json.loads(row['other_params_json'])
            assert row['account']==m['account'] and row['code_commit']==m['code_commit'] and row['split']=='train'
            assert params['cohort_sha256']==sha(cohort_path) and params['evaluator_binding']==runtime['binding']
        reports.append(dict(support=sr['support_id'],cells=len(seen),whole_embeddings=len(emb),
            dimensions=sorted(dims),contract_valid_na=valid_na))
    found={}
    for pin in read('outputs/v25/RUN_REGISTRY.index.json')['files']:
        with Path(pin['path']).open() as f:matches=[r for r in csv.DictReader(f) if r['job']==folder.name]
        if matches:
            assert sha(pin['path'])==pin['sha256']
            for row in matches:assert row['run_id'] not in found;found[row['run_id']]=row
    assert found==incoming
    return dict(utc=datetime.now(timezone.utc).isoformat(),job=folder.name,ref=m['kernel_ref'],source_ids=expected,
        manifest_sha256=sha(path),result_sha256=sha(rp),source_hashes=m['source_hashes'],
        output_hashes=len(m['outputs']),supports=reports,registry_rows=len(found),worker_wall_s=r['wall_s'],
        scientific_compute_local=False,cohort_changed=False,quality_verdict='NO_PARTIAL_COHORT_VERDICT')

def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    _,_,authority=accepted_parity(ruling_path='outputs/v28/provenance/decision_parity_v28b_ruling.json')
    done=[]
    for path in sorted(Path('outputs/v25/jobs').glob('v26-*-score-*/manifest.json')):
        # K7 has its own locked nine-target/whole schema and collection audit.
        if path.parent.name.startswith('v26-k7-'):continue
        m=read(path)
        if m.get('scoring_profile')!='decision' or m['status']!='COMPLETE' or not m.get('end_utc'):continue
        target=Path('outputs/v28/provenance/decision_collections')/(path.parent.name+'.json')
        if target.exists():continue
        record=verify(path,authority);target.parent.mkdir(exist_ok=True)
        target.write_text(json.dumps(record,indent=2)+'\n');done.append(record['job'])
    print(json.dumps(dict(newly_verified=done,scientific_compute_local=False)))

if __name__=='__main__':main()
