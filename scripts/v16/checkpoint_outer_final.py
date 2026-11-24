"""Preserve inherited completed controls without rerunning exclusive experiments."""
from common import *


def output(args):return subprocess.check_output(args,text=True).strip()


def main():
    ctx=launch('outer-final-checkpoint',__file__,device='git-network',parameters=dict(
        branch='research-v5-panel',pr=4,new_real_trials=0,new_B1_scores=0,new_gpu_hours=0))
    dest=OUT/'outer-final-checkpoint';dest.mkdir()
    assert output(['git','branch','--show-current'])=='research-v5-panel'
    assert not output(['git','diff','--cached','--name-only'])
    old=output(['git','rev-parse','HEAD'])
    assert output(['git','ls-remote','origin','refs/heads/research-v5-panel']).split()[0]==old
    repo='ntbaoheyhey/sc203-spambase-stability'
    pr=json.loads(output(['gh','pr','view','4','--repo',repo,'--json','state,isDraft,headRefName,headRefOid,url']))
    assert pr['isDraft'] and pr['state']=='OPEN' and pr['headRefOid']==old
    assert json.loads(output(['gh','api','repos/'+repo,'--jq','{private:.private}']))['private']
    previous=subprocess.check_output(['git','show','HEAD:'+str(REGISTRY)])
    assert REGISTRY.read_bytes().startswith(previous)
    entries=[json.loads(line) for line in REGISTRY.read_text().splitlines()]
    assert len(entries)==len({r['run_id'] for r in entries})
    ids=['v16_b1_outer_final_controls','v16_selection_coverage_cost_audit']
    selected=[]
    for run_id in ids:
        row=next(r for r in entries if r['run_id']==run_id)
        receipt=read(row['artifacts'][0]['path'])
        assert sha(receipt['script'])==row['script_sha256_at_launch']
        selected.append(Path(receipt['script']))
        for pin in row['artifacts']:
            assert artifact(pin['path'])==pin
            selected.append(Path(pin['path']))
    test=read(OUT/'b1-outer-final-controls/result.json')
    assert test['status']=='PASS' and test['total']==test['passed']==23
    pin=read(OUT/'b1-outer-final-controls/intent.json')['implementation']
    assert artifact(pin['path'])==pin
    selected.append(Path(pin['path']))
    assert read(OUT/'selection-coverage-cost-audit/result.json')['new_real_trials']==0
    protected=[]
    for name in ['TA_ADDENDUM_DIRECTION_B.md','TA_ADDENDUM_DIRECTION_B.pdf']:
        path=DOCS/name
        assert path.read_bytes()==subprocess.check_output(['git','show','7e97845e:docs/v16/'+name])
        protected.append(artifact(path))
    assert not Path('FROZEN_SELECTION_v16.json').exists()
    put(dest/'intent.json',dict(utc=now(),head_before=old,pr_before=pr,private=True,
        protected_d1=protected,parameters=ctx['parameters']))
    docs=['HANDOFF_v16.md','WS5_IMPLEMENTATION_STATUS.md','WS5_OUTER_AND_FINAL.md','WS5_COVERAGE_AND_COST.md']
    for name in docs:
        saved=dest/'documents'/name;saved.parent.mkdir(exist_ok=True);saved.write_bytes((DOCS/name).read_bytes())
    put(dest/'precommit.json',dict(utc=now(),status='PASS',inherited_controls=23,
        matched_source_and_evidence_hashes=True,registry_append_only=True,d1_unchanged=True,
        original_gates_unchanged=True,new_real_trials=0,new_gpu_hours=0))
    record(ctx,'v16_outer_final_checkpoint',[dest/'intent.json',dest/'precommit.json'],status='PASS')
    selected.extend([REGISTRY,Path(ctx['script']),Path(ctx['receipt']),*[DOCS/n for n in docs]])
    selected.extend(p for p in dest.rglob('*') if p.is_file())
    for path in selected:
        assert path.is_file() and not path.is_symlink()
        raw=path.read_bytes()
        assert ('/'+'Users'+'/').encode() not in raw, 'Absolute path in '+str(path)
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}',raw)
        assert len(raw)<8_000_000
    subprocess.run(['git','add','--',*sorted({str(p) for p in selected})],check=True)
    assert set(output(['git','diff','--cached','--name-only']).splitlines())<={str(p) for p in selected}
    subprocess.run(['git','diff','--cached','--check'],check=True)
    stop()
    for name,cmd in [('commit',['git','commit','-m','research(v16): verify held-out isolation and fixed candidate selection']),
                     ('push',['git','push','origin','HEAD:refs/heads/research-v5-panel'])]:
        run=subprocess.run(cmd,text=True,capture_output=True)
        (dest/(name+'.redacted.log')).write_text(redact(run.stdout+'\n'+run.stderr))
        assert run.returncode==0,name+' failed; retained redacted log'
    head=output(['git','rev-parse','HEAD'])
    assert output(['git','ls-remote','origin','refs/heads/research-v5-panel']).split()[0]==head
    result=dict(utc=now(),status='PASS',head=head,private=True,pr_update_pending=True,
        new_real_trials=0,new_B1_scores=0,new_gpu_hours=0,protected_d1=protected)
    put(dest/'result.json',result)
    print(json.dumps({k:v for k,v in result.items() if k!='protected_d1'}))


if __name__=='__main__':main()
