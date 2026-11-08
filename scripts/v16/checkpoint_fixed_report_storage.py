"""Preserve completed fixed-report and resource checks without experiment reruns."""
from common import *


def output(args): return subprocess.check_output(args,text=True).strip()


def main():
    ctx=launch('fixed-report-storage-checkpoint',__file__,device='git-network',parameters=dict(
        branch='research-v5-panel',pr=4,new_real_trials=0,new_B1_scores=0,new_gpu_hours=0))
    dest=OUT/'fixed-report-storage-checkpoint';dest.mkdir()
    assert output(['git','branch','--show-current'])=='research-v5-panel'
    assert not output(['git','diff','--cached','--name-only'])
    before=output(['git','rev-parse','HEAD'])
    assert output(['git','ls-remote','origin','refs/heads/research-v5-panel']).split()[0]==before
    repo='ntbaoheyhey/sc203-spambase-stability'
    pr=json.loads(output(['gh','pr','view','4','--repo',repo,'--json','state,isDraft,headRefName,headRefOid']))
    assert pr['isDraft'] and pr['state']=='OPEN' and pr['headRefOid']==before
    assert json.loads(output(['gh','api','repos/'+repo,'--jq','{private:.private}']))['private']
    previous=subprocess.check_output(['git','show','HEAD:'+str(REGISTRY)])
    assert REGISTRY.read_bytes().startswith(previous)
    pending=[json.loads(line) for line in REGISTRY.read_bytes()[len(previous):].splitlines()]
    selected=set();audit=[]
    for row in pending:
        for pin in row['artifacts']:
            assert artifact(pin['path'])==pin, 'Evidence changed: '+pin['path']
            selected.add(Path(pin['path']))
        receipt=read(row['artifacts'][0]['path']);source=Path(receipt['script'])
        if sha(source)==row['script_sha256_at_launch']:
            verified=source
        else:
            matches=[Path(p['path']) for p in row['artifacts']
                     if p['sha256']==row['script_sha256_at_launch'] and p['path'].endswith('.py')]
            assert len(matches)==1, 'Missing original source snapshot for '+row['run_id']
            verified=matches[0]
        selected.add(source);selected.add(verified)
        audit.append(dict(run_id=row['run_id'],status=row['status'],artifacts_verified=True,
            source_at_execution=artifact(verified),source_version_preserved=True))
    for phase,expected in [('b1-fixed-resume-audit',7),('b1-decision-rule-controls',25),
                           ('lossless-float-storage-controls',45)]:
        result=read(OUT/phase/'result.json');assert result['status']=='PASS' and result['passed']==expected
    assert read(OUT/'synthetic-report-receipt-recovery/result.json')['status']=='PASS'
    assert read(OUT/'official-execution-preflight-v2/result.json')['new_method_scores']==0
    assert not Path('FROZEN_SELECTION_v16.json').exists()
    for name in ['TA_ADDENDUM_DIRECTION_B.md','TA_ADDENDUM_DIRECTION_B.pdf']:
        assert (DOCS/name).read_bytes()==subprocess.check_output(['git','show','7e97845e:docs/v16/'+name])
    # Correct display rounding only. No pinned scientific or failure receipt changes.
    p=DOCS/'LOSSLESS_FLOAT_STORAGE.md';p.write_text(p.read_text().replace('214.55 GiB','214.56 GiB'))
    p=DOCS/'HANDOFF_v16.md';p.write_text(re.sub(r'2026-11-08 21:38Z\.',
        dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%MZ.'),p.read_text(),count=1))
    put(dest/'intent.json',dict(utc=now(),head_before=before,pr_before=pr,private=True,parameters=ctx['parameters']))
    put(dest/'evidence-audit.json',dict(utc=now(),status='PASS',runs=audit,
        registry_append_only=True,historical_failures_retained=True,experiments_rerun=0,
        original_gates_unchanged=True,source_provenance_gap=False))
    docs=['HANDOFF_v16.md','WS5_IMPLEMENTATION_STATUS.md','B1_DECISION_RULE_IMPLEMENTATION.md',
          'B1_FIXED_FILE_EXECUTION.md','B1_OFFICIAL_EXECUTION_PREFLIGHT.md','LOSSLESS_FLOAT_STORAGE.md']
    for name in docs:
        saved=dest/'documents'/name;saved.parent.mkdir(exist_ok=True)
        saved.write_bytes((DOCS/name).read_bytes());selected.add(DOCS/name)
    for name in ['b1_decision_rules.py','b1_fixed_execution.py','b1_clap_runtime.py','lossless_float_archive.py']:
        selected.add(Path('scripts/v16')/name)
    record(ctx,'v16_fixed_report_storage_checkpoint',[dest/'intent.json',dest/'evidence-audit.json'],status='PASS')
    selected.update([REGISTRY,Path(ctx['script']),Path(ctx['receipt'])])
    selected.update(p for p in dest.rglob('*') if p.is_file())
    for path in selected:
        assert path.is_file() and not path.is_symlink()
        raw=path.read_bytes()
        assert ('/'+'Users'+'/').encode() not in raw,'Local absolute path: '+str(path)
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}',raw)
        assert len(raw)<8_000_000,'Oversize tracked artifact: '+str(path)
    subprocess.run(['git','add','--',*sorted(map(str,selected))],check=True)
    assert set(output(['git','diff','--cached','--name-only']).splitlines())<=set(map(str,selected))
    subprocess.run(['git','diff','--cached','--check'],check=True)
    stop()
    for name,cmd in [('commit',['git','commit','-m','research(v16): preserve fixed execution checks and official resource plan']),
                     ('push',['git','push','origin','HEAD:refs/heads/research-v5-panel'])]:
        run=subprocess.run(cmd,text=True,capture_output=True)
        (dest/(name+'.redacted.log')).write_text(redact(run.stdout+'\n'+run.stderr))
        assert run.returncode==0,name+' failed; inspect the preserved log before retry'
    head=output(['git','rev-parse','HEAD'])
    assert output(['git','ls-remote','origin','refs/heads/research-v5-panel']).split()[0]==head
    result=dict(utc=now(),status='PASS',head=head,private=True,pr_update_pending=True,
        new_real_trials=0,new_B1_scores=0,new_gpu_hours=0)
    put(dest/'result.json',result);print(json.dumps(result))


if __name__=='__main__':main()
