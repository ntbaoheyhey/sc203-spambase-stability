"""Save bounded-renderer evidence; no experiment or output cleanup."""
from common import *


def output(args):return subprocess.check_output(args,text=True).strip()


def main():
    ctx=launch('streaming-checkpoint-v2',__file__,device='git-network',parameters=dict(
        branch='research-v5-panel',pr=4,new_official_B1_scores=0,new_gpu_hours=0))
    dest=OUT/'streaming-checkpoint-v2';dest.mkdir()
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
    pending=[json.loads(x) for x in REGISTRY.read_bytes()[len(previous):].splitlines()]
    snapshots={
        'v16_b1_streaming_render_controls':OUT/'b1-streaming-render-controls/source_at_failure.py',
        'v16_b1_streaming_render_controls_v2':OUT/'b1-streaming-render-controls-v2/test_at_pass.py'}
    chosen=set();audit=[]
    for row in pending:
        for pin in row['artifacts']:
            assert artifact(pin['path'])==pin
            chosen.add(Path(pin['path']))
        launch_receipt=read(row['artifacts'][0]['path'])
        source=snapshots.get(row['run_id'],Path(launch_receipt['script']))
        assert sha(source)==row['script_sha256_at_launch']
        chosen.add(source)
        audit.append(dict(run_id=row['run_id'],status=row['status'],source=artifact(source),
            all_receipt_hashes_verified=True))
    assert read(OUT/'b1-streaming-render-controls/result.json')['status']=='FAIL'
    assert read(OUT/'b1-streaming-render-controls-v2/result.json')['passed']==58
    assert read(OUT/'b1-streaming-render-controls-v3/result.json')['passed']==61
    capacity=read(OUT/'streaming-capacity-audit/result.json')
    assert capacity['fixed_test_fits_without_entropy_saving'] and not capacity['full_test_and_150_trials_fit']
    assert not Path('FROZEN_SELECTION_v16.json').exists()
    for name in ['TA_ADDENDUM_DIRECTION_B.md','TA_ADDENDUM_DIRECTION_B.pdf']:
        assert (DOCS/name).read_bytes()==subprocess.check_output(['git','show','7e97845e:docs/v16/'+name])
    put(dest/'intent.json',dict(utc=now(),head_before=before,pr_before=pr,
        private=True,original_gates_unchanged=True,parameters=ctx['parameters']))
    put(dest/'audit.json',dict(utc=now(),status='PASS',runs=audit,registry_append_only=True,
        no_official_B1_scores=True,no_original_failure_removed=True,D1_bytes_unchanged=True))
    docs=['HANDOFF_v16.md','NEEDS_HUMAN.md','B1_STREAMING_EXECUTION.md',
        'PROPOSED_GATE_AMENDMENT_PQ_ADDENDUM.md']
    for name in docs:
        p=dest/'documents'/name;p.parent.mkdir(exist_ok=True);p.write_bytes((DOCS/name).read_bytes())
        chosen.add(DOCS/name)
    for phase in ['streaming-render-review','b1-streaming-render-controls',
                  'b1-streaming-render-controls-v2','b1-streaming-render-controls-v3','streaming-capacity-audit','streaming-checkpoint']:
        chosen.update(p for p in (OUT/phase).rglob('*') if p.is_file())
    for name in ['b1_streaming_render.py','test_b1_streaming_render.py','lossless_dyadic_archive.py','audit_streaming_capacity.py']:
        chosen.add(Path('scripts/v16')/name)
    record(ctx,'v16_streaming_checkpoint_v2',[dest/'intent.json',dest/'audit.json'],status='PASS')
    chosen.update([REGISTRY,Path(ctx['script']),Path(ctx['receipt'])])
    chosen.update(p for p in dest.rglob('*') if p.is_file())
    for p in chosen:
        assert p.is_file() and not p.is_symlink()
        raw=p.read_bytes()
        assert not re.search(rb'/' + rb'Users' + rb'/[A-Za-z0-9_.-]+/',raw),str(p)
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}',raw)
        assert len(raw)<8_000_000,str(p)
    subprocess.run(['git','add','--',*sorted(map(str,chosen))],check=True)
    assert set(output(['git','diff','--cached','--name-only']).splitlines())<=set(map(str,chosen))
    subprocess.run(['git','diff','--cached','--check'],check=True)
    stop()
    for name,cmd in [('commit',['git','commit','-m','research(v16): bound B1 rendering and preserve exact comparator storage']),
                     ('push',['git','push','origin','HEAD:refs/heads/research-v5-panel'])]:
        result=subprocess.run(cmd,text=True,capture_output=True)
        (dest/(name+'.redacted.log')).write_text(redact(result.stdout+'\n'+result.stderr))
        assert result.returncode==0,name+' failed; inspect receipt before retry'
    head=output(['git','rev-parse','HEAD'])
    assert output(['git','ls-remote','origin','refs/heads/research-v5-panel']).split()[0]==head
    result=dict(utc=now(),status='PASS',head=head,private=True,pr_update_pending=True,
        new_official_B1_scores=0,new_gpu_hours=0)
    put(dest/'result.json',result);print(json.dumps(result))


if __name__=='__main__':
    failure=OUT/'streaming-checkpoint/result.json'
    assert not failure.exists()
    ctx=launch('streaming-publication-failure',__file__,device='git-network',parameters=dict(experiments_rerun=0))
    put(failure,dict(utc=now(),status='FAIL',failed_action='Pre-stage path scan',
        reason='Scanner matched its own directory-prefix literal, not an actual user path',
        staged_files=0,commit_created=False,push_attempted=False,
        earlier_PASS_means_evidence_audit_only=True,original_runtime_seconds=None,
        original_source=artifact('scripts/v16/checkpoint_streaming.py')))
    record(ctx,'v16_streaming_publication_failure',[failure,Path('scripts/v16/checkpoint_streaming.py')],
        status='FAIL',parent='v16_streaming_checkpoint')
    main()
