"""Publish reviewed bounded scoring evidence to the existing private draft only."""
from common import *


def out(args):return subprocess.check_output(args,text=True).strip()


def main():
    ctx=launch('streaming-score-checkpoint',__file__,device='git-network',parameters=dict(
        branch='research-v5-panel',pr=4,new_official_B1_scores=0,new_gpu_hours=0))
    dest=OUT/'streaming-score-checkpoint';dest.mkdir()
    assert out(['git','branch','--show-current'])=='research-v5-panel'
    assert not out(['git','diff','--cached','--name-only'])
    before=out(['git','rev-parse','HEAD'])
    assert out(['git','ls-remote','origin','refs/heads/research-v5-panel']).split()[0]==before
    repo='ntbaoheyhey/sc203-spambase-stability'
    pr=json.loads(out(['gh','pr','view','4','--repo',repo,'--json','state,isDraft,headRefName,headRefOid,body']))
    assert pr['state']=='OPEN' and pr['isDraft'] and pr['headRefOid']==before
    assert json.loads(out(['gh','api','repos/'+repo,'--jq','{private:.private}']))['private']
    old=subprocess.check_output(['git','show','HEAD:'+str(REGISTRY)])
    assert REGISTRY.read_bytes().startswith(old)
    pending=[json.loads(x) for x in REGISTRY.read_bytes()[len(old):].splitlines()]
    chosen=set();audit=[]
    for row in pending:
        for pin in row['artifacts']:
            assert artifact(pin['path'])==pin
            chosen.add(Path(pin['path']))
        launch_receipt=read(row['artifacts'][0]['path'])
        assert sha(launch_receipt['script'])==row['script_sha256_at_launch']
        chosen.add(Path(launch_receipt['script']))
        audit.append(dict(run_id=row['run_id'],status=row['status'],all_receipt_hashes_verified=True))
    first=read(OUT/'b1-streaming-score-controls/result.json')
    repaired=read(OUT/'streaming-score-order-recovery/result.json')
    assert first['status']=='FAIL' and repaired['status']=='PASS' and repaired['passed']==21
    assert repaired['new_metric_calls']==0 and repaired['scalar_rows']==108
    assert not Path('FROZEN_SELECTION_v16.json').exists()
    for name in ('TA_ADDENDUM_DIRECTION_B.md','TA_ADDENDUM_DIRECTION_B.pdf'):
        assert (DOCS/name).read_bytes()==subprocess.check_output(['git','show','7e97845e:docs/v16/'+name])
    put(dest/'intent.json',dict(utc=now(),head_before=before,private=True,
        pr_before={k:v for k,v in pr.items() if k!='body'},parameters=ctx['parameters']))
    put(dest/'audit.json',dict(utc=now(),status='PASS',runs=audit,registry_append_only=True,
        original_failure_retained=True,no_official_B1_scores=True,D1_bytes_unchanged=True))
    for phase in ('streaming-score-import-failure','b1-streaming-score-controls','streaming-score-order-recovery'):
        chosen.update(p for p in (OUT/phase).rglob('*') if p.is_file())
    for name in ('HANDOFF_v16.md','B1_STREAMING_EXECUTION.md'):
        p=dest/'documents'/name;p.parent.mkdir(exist_ok=True);p.write_bytes((DOCS/name).read_bytes())
        chosen.add(DOCS/name)
    for name in ('b1_streaming_scores.py','test_b1_streaming_scores.py','record_streaming_import_failure.py','recover_streaming_score_order.py'):
        chosen.add(Path('scripts/v16')/name)
    record(ctx,'v16_streaming_score_checkpoint',[dest/'intent.json',dest/'audit.json'],status='PASS')
    chosen.update([REGISTRY,Path(ctx['script']),Path(ctx['receipt'])])
    chosen.update(p for p in dest.rglob('*') if p.is_file())
    for p in chosen:
        assert p.is_file() and not p.is_symlink()
        raw=p.read_bytes()
        assert not re.search(rb'/' + rb'Users' + rb'/[A-Za-z0-9_.-]+/',raw),str(p)
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}',raw),str(p)
        assert len(raw)<8_000_000,str(p)
    subprocess.run(['git','add','--',*sorted(map(str,chosen))],check=True)
    assert set(out(['git','diff','--cached','--name-only']).splitlines())<=set(map(str,chosen))
    subprocess.run(['git','diff','--cached','--check'],check=True);stop()
    for name,cmd in [('commit',['git','commit','-m','research(v16): connect resumable per-sample scoring and verify lossless recovery']),
        ('push',['git','push','origin','HEAD:refs/heads/research-v5-panel'])]:
        result=subprocess.run(cmd,text=True,capture_output=True)
        (dest/(name+'.redacted.log')).write_text(redact(result.stdout+'\n'+result.stderr))
        assert result.returncode==0,name+' failed; inspect before retry'
    head=out(['git','rev-parse','HEAD'])
    assert out(['git','ls-remote','origin','refs/heads/research-v5-panel']).split()[0]==head
    paragraph=('The bounded per-sample scorer is connected at `'+head[:8]+'`. On one generated 29.954-second stereo signal, '
        'all nine scalar/PQ branches and ten CLAP vectors executed. A JSON row-order bug interrupted summary resume; '
        'the exact source and FAIL remain. An explicit serialization-only recovery retained all 28 durable evaluations '
        'and passed 21/21 integrity/resume controls with zero new model calls or transforms. Same-source second identities '
        'are fixtures, not independent observations. Measured generated-signal call times were 11.740 s scalar/PQ, '
        '6.681 s supplementary and 3.288 s CLAP; music throughput and peak memory remain unmeasured. '
        'Original KL/PQ/alignment gates remain closed, no real B1 score or trial exists, and the amendment remains pending. '
        'The metrics-only environment import failure is also retained; no package or GPU allocation changed.')
    body=pr['body'];marker='Existing synthetic checks also cover'
    assert marker in body
    body=body.replace(marker,paragraph+'\n\n'+marker,1)
    bodyfile=dest/'pr-body.md';bodyfile.write_text(body)
    update=subprocess.run(['gh','pr','edit','4','--repo',repo,'--body-file',str(bodyfile)],text=True,capture_output=True)
    (dest/'pr-update.redacted.log').write_text(redact(update.stdout+'\n'+update.stderr))
    assert update.returncode==0,'PR body update failed'
    final=json.loads(out(['gh','pr','view','4','--repo',repo,'--json','state,isDraft,headRefOid']))
    assert final['state']=='OPEN' and final['isDraft'] and final['headRefOid']==head
    result=dict(utc=now(),status='PASS',head=head,private=True,pr=final,new_official_B1_scores=0,new_gpu_hours=0)
    put(dest/'result.json',result);print(json.dumps(result))


if __name__=='__main__':main()
