"""Exercise the single-use contract in isolated local synthetic repositories."""
from common import *
import copy
from b1_frozen_test import FrozenTest, FIXTURE_MARKER
from b1_score_cache import hash_value


def main():
    ctx=launch('b1-frozen-test-controls',__file__,parameters=dict(scope='synthetic_only',
        real_trials=0,actual_test_scores=0,fixture_git_remotes=False,real_freeze_created=False))
    dest=OUT/'b1-frozen-test-controls';dest.mkdir()
    local=OUT/'local-only/b1-frozen-test-controls';local.mkdir()
    source=OUT/'b1-outer-final-controls/synthetic-selection-summary.json'
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        implementation=artifact('scripts/v16/b1_frozen_test.py'),synthetic_selection=artifact(source)))
    checks=[]
    def check(name,condition):checks.append(dict(name=name,passed=bool(condition)))
    def reject(name,call):
        try:call();ok=False
        except (ValueError,RuntimeError,InterruptedError,subprocess.CalledProcessError,BlockingIOError):ok=True
        check(name,ok)
    def command(repo,*args):
        return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.PIPE)
    def commit(repo):
        command(repo,'add','--','selection.json','manifest.json','SYNTHETIC_FROZEN_SELECTION.json')
        command(repo,'-c','user.name=SC203 Synthetic Fixture','-c','user.email=fixture@invalid.example',
                'commit','--quiet','-m','Commit synthetic protocol fixture')
    def fixture(name,*,committed=True,mutate=None):
        repo=local/name;repo.mkdir();command(repo,'init','--quiet')
        (repo/'.git/SC203_SYNTHETIC_FIXTURE').write_bytes(FIXTURE_MARKER)
        summary=read(source);runtime=dict(recipe=hash_value('invented fixture recipe'))
        rows=[dict(sample_id=f'synthetic-test-{i}',source_id=f'synthetic-held-source-{i//2}',
                   official_split='synthetic',attributes=['comp'],audio_sha256=hash_value(['fake-audio',i])) for i in range(6)]
        put(repo/'selection.json',summary);put(repo/'manifest.json',rows)
        frozen=dict(schema=1,scope='synthetic',status='SYNTHETIC_FREEZE',config=summary['chosen_config'],
            routes=summary['final_fitting']['routes'],denominators=summary['final_fitting']['denominators'],
            selection_sources=summary['final_fitting']['fitting_sources'],
            selection_result=dict(path='selection.json',sha256=sha(repo/'selection.json')),
            test_manifest_sha256=hash_value(rows),runtime_sha256=hash_value(runtime),utc=now())
        if mutate:mutate(frozen,rows,summary)
        (repo/'selection.json').write_text(json.dumps(summary))
        frozen['selection_result']['sha256']=sha(repo/'selection.json')
        (repo/'manifest.json').write_text(json.dumps(rows))
        put(repo/'SYNTHETIC_FROZEN_SELECTION.json',frozen)
        if committed:commit(repo)
        return repo,dict(freeze_path='SYNTHETIC_FROZEN_SELECTION.json',manifest_path='manifest.json',runtime=runtime,scope='synthetic')
    class Provider:
        def __init__(self):self.calls=[]
        def __call__(self,row,freeze):
            self.calls.append(row['sample_id']);freeze['routes']['comp']='S'
            return dict(ssim=.5+len(self.calls)*.001,pq=7.,kl=.8)

    repo,args=fixture('normal');p=Provider();runner=FrozenTest(repo,**args)
    reject('second_writer_excluded',lambda:FrozenTest(repo,**args))
    result=runner.evaluate(p);events=runner.path.read_bytes()
    check('six_samples_exactly_once',len(p.calls)==len(set(p.calls))==result['samples']==6)
    check('callback_cannot_mutate_frozen_routes',runner.freeze['routes']==read(repo/'SYNTHETIC_FROZEN_SELECTION.json')['routes'])
    check('each_sample_has_one_intent_and_completion',len(runner.events)==13 and set(runner.states.values())=={'COMPLETE'})
    check('same_instance_repeat_does_not_call_provider',runner.evaluate(p)==result and len(p.calls)==6)
    runner.close();runner=FrozenTest(repo,**args)
    check('reopen_result_identical_without_rescoring',runner.evaluate(p)==result and len(p.calls)==6 and runner.path.read_bytes()==events)
    check('real_test_execution_never_claimed',result['actual_test_scores']==0 and not result['external_execution_verified'])
    runner.close()
    # A fresh freeze commit cannot reset the repository-wide one-test registry.
    frozen=read(repo/'SYNTHETIC_FROZEN_SELECTION.json');frozen['utc']=now()
    (repo/'SYNTHETIC_FROZEN_SELECTION.json').write_text(json.dumps(frozen));commit(repo)
    reject('new_freeze_commit_cannot_reset_test_registry',lambda:FrozenTest(repo,**args))
    check('rejected_rebind_leaves_original_journal_unchanged',(repo/'.v16-synthetic-test-once/events.jsonl').read_bytes()==events)

    repo,args=fixture('uncommitted',committed=False)
    reject('uncommitted_freeze_rejected',lambda:FrozenTest(repo,**args))
    check('uncommitted_freeze_creates_no_test_state',not (repo/'.v16-synthetic-test-once').exists())
    reject('official_scope_rejected_before_creation',lambda:FrozenTest(local/'forbidden',**dict(args,scope='official_test')))
    check('official_rejection_has_no_files',not (local/'forbidden').exists())
    repo,args=fixture('dirty');runner=FrozenTest(repo,**args);p=Provider()
    frozen=repo/'SYNTHETIC_FROZEN_SELECTION.json';frozen.write_bytes(frozen.read_bytes()+b' ')
    reject('dirty_lock_blocks_scorer',lambda:runner.evaluate(p))
    check('dirty_lock_no_calls_or_intents',not p.calls and len(runner.events)==1);runner.close()
    repo,args=fixture('staged');raw=(repo/'manifest.json').read_bytes()
    (repo/'manifest.json').write_bytes(raw+b' ');command(repo,'add','manifest.json');(repo/'manifest.json').write_bytes(raw)
    reject('staged_manifest_change_rejected',lambda:FrozenTest(repo,**args))
    repo,args=fixture('runtime')
    reject('different_runtime_rejected',lambda:FrozenTest(repo,**dict(args,runtime=dict(recipe=hash_value('changed')))))
    def overlap(frozen,rows,summary):
        rows[0]['source_id']=frozen['selection_sources'][0];frozen['test_manifest_sha256']=hash_value(rows)
    repo,args=fixture('overlap',mutate=overlap)
    reject('source_leakage_rejected',lambda:FrozenTest(repo,**args))
    repo,args=fixture('tampered-config',mutate=lambda f,r,s:f['config'].update(alpha=.05))
    # fixture dictionaries share their config; change only the freeze now.
    frozen=read(repo/'SYNTHETIC_FROZEN_SELECTION.json');frozen['config']['alpha']=.07
    (repo/'SYNTHETIC_FROZEN_SELECTION.json').write_text(json.dumps(frozen));commit(repo)
    reject('lock_cannot_change_selected_configuration',lambda:FrozenTest(repo,**args))

    repo,args=fixture('failure');runner=FrozenTest(repo,**args);p=Provider()
    def fail(row,freeze):p.calls.append(row['sample_id']);raise RuntimeError('Injected metric interruption')
    reject('provider_failure_surfaces',lambda:runner.evaluate(fail));runner.close()
    runner=FrozenTest(repo,**args)
    reject('ambiguous_prior_execution_never_reinvoked',lambda:runner.evaluate(p))
    check('failure_keeps_only_original_intent_and_call',len(p.calls)==1 and len(runner.events)==2)
    runner.close()
    repo,args=fixture('after-durable-result');runner=FrozenTest(repo,**args);p=Provider();original=runner._append
    def interrupted(kind,payload):
        if kind=='COMPLETE':raise InterruptedError('Injected interruption after durable score, before completion')
        return original(kind,payload)
    runner._append=interrupted
    reject('durable_score_interruption_surfaces',lambda:runner.evaluate(p))
    check('interrupted_result_retained',runner._result_path('synthetic-test-0').exists() and len(p.calls)==1)
    runner.close();runner=FrozenTest(repo,**args);resumed=runner.evaluate(p)
    check('durable_score_recovered_without_second_call',len(p.calls)==len(set(p.calls))==resumed['samples']==6)
    runner.close()
    repo,args=fixture('corrupted-score');runner=FrozenTest(repo,**args);p=Provider();runner.evaluate(p)
    path=runner._result_path('synthetic-test-0');v=read(path);v['scores']['ssim']=1.
    path.write_text(json.dumps(v));runner.close();runner=FrozenTest(repo,**args)
    reject('modified_completed_score_rejected',lambda:runner.evaluate(p))
    check('corruption_does_not_trigger_rescore',len(p.calls)==6);runner.close()
    repo,args=fixture('stopped');runner=FrozenTest(repo,**args);p=Provider()
    def stop_fixture():raise InterruptedError('Injected STOP predicate; real root STOP absent')
    runner._check_stop=stop_fixture
    reject('STOP_blocks_next_score',lambda:runner.evaluate(p))
    check('STOP_uses_no_test_sample',not p.calls and len(runner.events)==1);runner.close()
    check('real_frozen_selection_absent',not Path('FROZEN_SELECTION_v16.json').exists())
    result=dict(utc=now(),status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
        total=len(checks),passed=sum(c['passed'] for c in checks),checks=checks,
        real_trials=0,actual_test_scores=0,real_freeze_created=False,
        fixture_commits_only=True,known_limit='No official-data gate or metric execution adapter')
    put(dest/'result.json',result)
    record(ctx,'v16_b1_frozen_test_controls',[dest/'intent.json',dest/'result.json'],status=result['status'],split='synthetic')
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}));assert result['status']=='PASS'


if __name__=='__main__':main()
