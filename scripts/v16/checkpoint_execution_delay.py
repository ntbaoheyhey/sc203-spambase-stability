"""Preserve inherited completed execution/phase work, with no rerun."""
from common import *


def output(args):
    return subprocess.check_output(args, text=True).strip()


def main():
    ctx = launch('execution-delay-checkpoint', __file__, device='git-network', parameters=dict(
        branch='research-v5-panel', pr=4, new_real_trials=0, new_B1_scores=0, new_gpu_hours=0))
    dest = OUT/'execution-delay-checkpoint'; dest.mkdir()
    assert output(['git','branch','--show-current']) == 'research-v5-panel'
    assert not output(['git','diff','--cached','--name-only'])
    head = output(['git','rev-parse','HEAD'])
    assert output(['git','ls-remote','origin','refs/heads/research-v5-panel']).split()[0] == head
    repo = 'ntbaoheyhey/sc203-spambase-stability'
    pr = json.loads(output(['gh','pr','view','4','--repo',repo,'--json','state,isDraft,headRefName,headRefOid']))
    assert pr['isDraft'] and pr['state'] == 'OPEN' and pr['headRefOid'] == head
    assert json.loads(output(['gh','api','repos/'+repo,'--jq','{private:.private}']))['private']
    old = subprocess.check_output(['git','show','HEAD:'+str(REGISTRY)])
    assert REGISTRY.read_bytes().startswith(old)
    selected = set(); audit = []
    for line in REGISTRY.read_bytes()[len(old):].splitlines():
        row = json.loads(line)
        for pin in row['artifacts']:
            assert artifact(pin['path']) == pin
            selected.add(Path(pin['path']))
        receipt = read(row['artifacts'][0]['path'])
        assert sha(receipt['script']) == row['script_sha256_at_launch']
        selected.add(Path(receipt['script']))
        audit.append(dict(run_id=row['run_id'], artifacts_verified=True, source_verified=True))
    for name, expected in [('b1-file-execution-controls',18),('alignment-residual-delay-val',87)]:
        result = read(OUT/name/'result.json')
        assert result.get('passed',result.get('synthetic_controls_passed')) == expected
    for name in ['TA_ADDENDUM_DIRECTION_B.md','TA_ADDENDUM_DIRECTION_B.pdf']:
        assert (DOCS/name).read_bytes() == subprocess.check_output(['git','show','7e97845e:docs/v16/'+name])
    assert not Path('FROZEN_SELECTION_v16.json').exists()
    put(dest/'intent.json',dict(utc=now(),head_before=head,pr_before=pr,private=True,parameters=ctx['parameters']))
    put(dest/'evidence-audit.json',dict(utc=now(),status='PASS',runs=audit,append_only_registry=True,
        inherited_failure_retained=True,reruns=0,original_gates_unchanged=True))
    docs = ['HANDOFF_v16.md','B1_STEP0_CHECKS.md','WS5_IMPLEMENTATION_STATUS.md',
            'WS5_FILE_EXECUTION.md','ALIGNMENT_RESIDUAL_DELAY.md']
    for name in docs:
        saved=dest/'documents'/name; saved.parent.mkdir(exist_ok=True)
        saved.write_bytes((DOCS/name).read_bytes()); selected.add(DOCS/name)
    selected.add(Path('scripts/v16/b1_execution.py'))
    record(ctx,'v16_execution_delay_checkpoint',[dest/'intent.json',dest/'evidence-audit.json'],status='PASS')
    selected.update([REGISTRY,Path(ctx['script']),Path(ctx['receipt'])])
    selected.update(p for p in dest.rglob('*') if p.is_file())
    for path in selected:
        assert path.is_file() and not path.is_symlink()
        raw=path.read_bytes()
        assert ('/'+'Users'+'/').encode() not in raw, 'Local absolute path: '+str(path)
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}',raw)
        assert len(raw)<8_000_000
    subprocess.run(['git','add','--',*sorted(map(str,selected))],check=True)
    assert set(output(['git','diff','--cached','--name-only']).splitlines()) <= set(map(str,selected))
    subprocess.run(['git','diff','--cached','--check'],check=True)
    stop()
    for name,cmd in [('commit',['git','commit','-m','research(v16): preserve file execution and residual-delay evidence']),
                     ('push',['git','push','origin','HEAD:refs/heads/research-v5-panel'])]:
        run=subprocess.run(cmd,text=True,capture_output=True)
        (dest/(name+'.redacted.log')).write_text(redact(run.stdout+'\n'+run.stderr))
        assert run.returncode==0, name+' failed; inspect retained log'
    head=output(['git','rev-parse','HEAD'])
    assert output(['git','ls-remote','origin','refs/heads/research-v5-panel']).split()[0] == head
    result=dict(utc=now(),status='PASS',head=head,private=True,pr_update_pending=True,
        new_real_trials=0,new_B1_scores=0,new_gpu_hours=0)
    put(dest/'result.json',result); print(json.dumps(result))


if __name__=='__main__': main()
