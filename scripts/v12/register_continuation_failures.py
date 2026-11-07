"""Append failed audit attempts honestly, with unknown CPU marked null."""
from continuation_common import *

def main():
    stop();events=[]
    cases=[
      ('learned_pq','CPU dependency namespace omitted pinned torchaudio default _CPU; no metric evaluated; one CPU repair, original log retained','failed_environment',None),
      ('learned_clap','Second embedding exceeds preregistered verification tolerance; stopped without retry or tolerance change','failed_metric',CONT/'learned-clap-blocker.json'),
      ('audio_identity','CPU audit did not handle 160 legacy receipts without formats; one schema repair; originals unchanged','failed_environment',None),
    ]
    for label,reason,status,blocker in cases:
        launch=CONT/(label+'-launch.json');r=read(launch);log=CONT/(label+'.log')
        elapsed=max(0.,log.stat().st_mtime-dt.datetime.fromisoformat(r['utc']).timestamp())
        snapshot=CONT/'source-snapshots'/(r['script_sha256_at_launch']+'.py')
        assert snapshot.exists() and sha(snapshot)==r['script_sha256_at_launch']
        row={k:r[k] for k in ['commit_sha','script_sha256_at_launch','phase','device','pid']}
        row.update(run_id='v12_continuation_failed_'+label,parent_run_id='v12_pilot_inputs',utc=now(),kind='metric',wall_s=elapsed,cpu_s=None,t4_hours=0,rtf=None,seed=11203,parameters={'reason':reason,'wall_s_source':'log mtime minus launch UTC; approximate elapsed, not an instrumented measurement','cpu_s_unknown':True,'source_snapshot':'retained/reconstructed after execution, SHA256 exactly matches launch; not falsely claimed saved at launch'},split='audit_only_no_test_scoring',metrics=[],artifacts=[artifact(p) for p in [launch,log,snapshot]+([blocker] if blocker else [])],status=status)
        assert row['run_id'] not in {json.loads(l)['run_id'] for l in REG.read_text().splitlines()}
        with REG.open('a') as f:f.write(json.dumps(row,ensure_ascii=False,allow_nan=False)+'\n');f.flush();os.fsync(f.fileno())
        events.append({'run_id':row['run_id'],'launch':artifact(launch),'log':artifact(log),'source_snapshot':artifact(snapshot),'reason':reason,'cpu_s':None,'approximate_elapsed_s':elapsed})
    put(CONT/'failed-attempts-accounting.json',{'utc':now(),'events':events,'prelaunch_repairs':[{'issue':'Literal newline escape in initial learned-audit source; syntax fixed before launch receipt or scoring','repairs':1,'limit_per_cpu_blocker':2},{'issue':'Two read-only inline wheel-source inspection commands had the same newline syntax error; corrected command was read-only','experimental_run':False}],'no_remote_retry':True,'no_scientific_tolerance_change':True})
    print('registered',len(events),'failed attempts; CPU unknown retained',flush=True)

if __name__=='__main__':main()
