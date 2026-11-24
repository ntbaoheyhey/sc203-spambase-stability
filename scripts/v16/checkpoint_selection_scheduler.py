"""Preserve synthetic scheduler/CV controls on the existing private draft branch."""
from common import *


def output(args):return subprocess.check_output(args,text=True).strip()


def main():
    ctx=launch('selection-scheduler-checkpoint',__file__,device='git-network',parameters=dict(
        branch='research-v5-panel',pr=4,keep_draft=True,new_real_trials=0,new_gpu_hours=0))
    dest=OUT/'selection-scheduler-checkpoint';dest.mkdir()
    repo='ntbaoheyhey/sc203-spambase-stability'
    assert output(['git','branch','--show-current'])=='research-v5-panel'
    assert not output(['git','diff','--cached','--name-only']),'Unreviewed staged files must be preserved separately'
    old=output(['git','rev-parse','HEAD'])
    remote=output(['git','ls-remote','origin','refs/heads/research-v5-panel']).split()[0]
    pr=json.loads(output(['gh','pr','view','4','--repo',repo,'--json','number,state,isDraft,headRefName,headRefOid,url']))
    assert old==remote==pr['headRefOid']
    assert pr['isDraft'] and pr['state']=='OPEN' and pr['headRefName']=='research-v5-panel'
    assert json.loads(output(['gh','api','repos/'+repo,'--jq','{private:.private}']))['private']
    previous=subprocess.check_output(['git','show','HEAD:'+str(REGISTRY)])
    assert REGISTRY.read_bytes().startswith(previous),'Append-only registry changed its historical prefix'
    entries=[json.loads(line) for line in REGISTRY.read_text().splitlines()]
    assert len(entries)==len({r['run_id'] for r in entries})
    tests={'b1-trial-journal-controls':32,'b1-trial-journal-controls-v2':48,
        'b1-importance-controls':21,'b1-score-cache-controls':22,'b1-selection-runner-controls':25}
    for name,count in tests.items():
        result=read(OUT/name/'result.json')
        assert result['status']=='PASS' and result['passed']==result['total']==count and result['real_trials']==0
    protected=[]
    for name in ['TA_ADDENDUM_DIRECTION_B.md','TA_ADDENDUM_DIRECTION_B.pdf']:
        path=DOCS/name
        assert path.read_bytes()==subprocess.check_output(['git','show','7e97845e:docs/v16/'+name])
        protected.append(artifact(path))
    assert not Path('FROZEN_SELECTION_v16.json').exists()
    put(dest/'intent.json',dict(utc=now(),head_before=old,pr_before=pr,private=True,
        tests=tests,protected_d1=protected,parameters=ctx['parameters'],registry_append_only=True))
    body=output(['gh','pr','view','4','--repo',repo,'--json','body','--jq','.body'])
    body=body.replace('persistent scheduling and importance extraction are still pending.',
        'persistent scheduling, importance extraction and cache/CV integration are now verified on synthetic fixtures; real selection remains blocked.')
    body+='''

The selection continuation verifies durable trial allocation (48 controls), per-study importance (21), cache identity (22) and integrated inner source CV (25). A 150-slot invented-score campaign retained one diagnosed failure and completed 149; failures were not replaced, and a stored result resumed without rescoring. Runtime/configuration/input/cache hashes are bound, ambiguous writes stop the current process, and original 32-control source/receipts remain preserved. Empty/constant/zero-total importance is undefined, never a fabricated uniform ranking.

These are software controls only: zero official-validation trials, zero B1 scores, no frozen configuration and no new GPU hours. Official-val scope is disconnected. Outer winner evaluation, final comparison, verified execution provenance and committed-freeze/test-once integration remain outstanding. Original alignment and KL/PQ parity FAILs, pending amendment, delivered D1 bytes and all locked win criteria remain unchanged.

- [Trial accounting and recovery](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v16/WS5_TRIAL_ACCOUNTING.md)
- [Score-cache contract](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v16/WS5_CACHE_CONTRACT.md)
'''
    (dest/'pr-body.md').write_text(body)
    scripts=['b1_trial_journal.py','test_b1_trial_journal.py','b1_importance.py','test_b1_importance.py',
        'b1_score_cache.py','test_b1_score_cache.py','b1_selection_runner.py','test_b1_selection_runner.py',
        'checkpoint_selection_scheduler.py']
    docs=['WS5_TRIAL_ACCOUNTING.md','WS5_CACHE_CONTRACT.md','WS5_IMPLEMENTATION_STATUS.md','HANDOFF_v16.md']
    selected=[Path('scripts/v16')/s for s in scripts]+[DOCS/d for d in docs]+[REGISTRY,Path(ctx['receipt'])]
    for name in tests:
        selected.extend(p for p in (OUT/name).iterdir() if p.is_file())
        selected.append(OUT/(name+'-launch.json'))
    selected.extend((OUT/'trial-journal-source-v1').glob('*.py'))
    for name in docs:
        saved=dest/'documents'/name;saved.parent.mkdir(exist_ok=True);saved.write_bytes((DOCS/name).read_bytes())
    put(dest/'precommit.json',dict(utc=now(),status='PASS',tests=tests,new_real_trials=0,
        new_B1_scores=0,new_gpu_hours=0,d1_unchanged=True,registry_append_only=True,
        gates_amended=False,private=True,draft=True))
    record(ctx,'v16_selection_scheduler_checkpoint',[dest/'intent.json',dest/'precommit.json',dest/'pr-body.md'],status='PASS')
    selected.extend(p for p in dest.rglob('*') if p.is_file())
    for path in selected:
        assert path.is_file() and not path.is_symlink()
        raw=path.read_bytes()
        assert ('/'+'Users'+'/').encode() not in raw,'Absolute local path in '+str(path)
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}',raw),'Credential-like bytes in '+str(path)
        assert len(raw)<8_000_000,'Oversize export '+str(path)
    subprocess.run(['git','add','--',*sorted({str(p) for p in selected})],check=True)
    staged=output(['git','diff','--cached','--name-only']).splitlines()
    assert set(staged)<={str(p) for p in selected}
    subprocess.run(['git','diff','--cached','--check'],check=True)
    stop()
    for name,cmd in [('commit',['git','commit','-m','research(v16): verify bounded resumable selection and cache provenance']),
                     ('push',['git','push','origin','HEAD:refs/heads/research-v5-panel'])]:
        run=subprocess.run(cmd,text=True,capture_output=True)
        (dest/(name+'.redacted.log')).write_text(redact(run.stdout+'\n'+run.stderr))
        assert run.returncode==0,name+' failed; inspect the retained redacted log'
    head=output(['git','rev-parse','HEAD'])
    assert output(['git','ls-remote','origin','refs/heads/research-v5-panel']).split()[0]==head
    subprocess.run(['gh','pr','edit','4','--repo',repo,'--body-file',str(dest/'pr-body.md')],check=True,capture_output=True)
    after=json.loads(output(['gh','pr','view','4','--repo',repo,'--json','number,state,isDraft,headRefName,headRefOid,url']))
    private=json.loads(output(['gh','api','repos/'+repo,'--jq','{private:.private}']))['private']
    assert after['headRefOid']==head and after['isDraft'] and after['state']=='OPEN' and private
    result=dict(utc=now(),status='PASS',head=head,private=private,pr=after,
        new_real_trials=0,new_B1_scores=0,new_gpu_hours=0,protected_d1=protected)
    put(dest/'result.json',result)
    print(json.dumps({k:v for k,v in result.items() if k!='protected_d1'}))


if __name__=='__main__':main()
