"""One-to-one official metadata and closed-gate audit; standard library only."""
from common import *
import builtins
import copy
import sys
import traceback
from unittest.mock import patch
import b1_official_plan as bridge


def main():
    phase='official-plan-binding-audit'
    ctx=launch(phase,__file__,device='metadata-only',parameters=dict(
        waveform_payload_reads=0,model_calls=0,new_gpu_hours=0,official_scores=0,
        source_aliases_allowed=False,scientific_gates_unchanged=True))
    dest=OUT/phase;dest.mkdir()
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        implementation=artifact(bridge.__file__),audit=artifact(__file__),
        inherited_manifest_result=artifact(bridge.ROOT/'result.json'),
        development_note='The inherited uncommitted bridge had a literal escaped newline/patch marker. Compilation initially refused it; corrected before this metadata run. No numerical execution occurred.'))
    checks=[]
    def check(name,ok):
        checks.append(dict(name=name,passed=bool(ok)))
        if not ok:raise AssertionError(name)
    def reject(name,call,expected=(ValueError,RuntimeError)):
        try:call()
        except expected:check(name,True)
        else:check(name,False)
    result={}
    try:
        test=bridge.load_plan('fixed_test');val=bridge.load_plan('validation')
        check('complete_official_test',len(test['rows'])==1400 and
              len({r['source_id'] for r in test['rows']})==200)
        check('complete_official_val',len(val['rows'])==64 and
              len({r['source_id'] for r in val['rows']})==64)
        check('one_to_one_paths_and_pins',all(
            plan['paths'][r['sample_id']][role]==r['audio'][branch]['path'] and
            plan['input_pins'][r['sample_id']][role]==r['audio'][branch]['sha256']
            for plan in (test,val) for r in plan['rows'] for branch,role in bridge.ROLE.items()))
        check('no_aliases_and_no_permission',all(p['metadata_only'] and
            not p['execution_authorized'] and not p['aliases_allowed'] for p in (test,val)))
        check('source_disjoint',not ({r['source_id'] for r in test['rows']}&
                                    {r['source_id'] for r in val['rows']}))
        check('all_original_failures_named',{r['gate'] for r in test['gates']['failures']}==
              {'Step0','external_scalar_parity','external_PQ_parity'})
        check('original_counts_retained',test['gates']['failures']==[
            dict(gate='Step0',status='FAIL',flags=387,limit=14),
            dict(gate='external_scalar_parity',status='FAIL',failures={'kl_x1000':139}),
            dict(gate='external_PQ_parity',status='FAIL',failures=4)])
        check('prereg_ancestor_verified',test['preregistration']['original_commit'].startswith('11b652c'))
        check('metadata_plan_deterministic',bridge.load_plan('fixed_test')==test)
        # Every mutation is of an in-memory metadata copy. Original files stay
        # byte-identical, and none of these cases can enter a scoring path.
        def mutation(name,change,which='test'):
            t=copy.deepcopy(test['rows']);v=copy.deepcopy(val['rows'])
            change(t if which=='test' else v)
            reject(name,lambda:bridge.validate_identities(t,v))
        mutation('missing_test_sample_refused',lambda rows:rows.pop())
        mutation('duplicate_sample_refused',lambda rows:rows.__setitem__(1,copy.deepcopy(rows[0])))
        mutation('source_variant_mismatch_refused',lambda rows:rows[0].update(source_id='1'))
        mutation('incorrect_variant_refused',lambda rows:rows[0].update(variant='deg7'))
        mutation('synthetic_identity_refused',lambda rows:rows[0].update(source_id='synthetic-1'))
        mutation('alias_field_refused',lambda rows:rows[0].update(aliases={'other':'id'}))
        mutation('test_as_val_refused',lambda rows:rows[0].update(official_split='val'))
        mutation('wrong_scope_refused',lambda rows:rows[0].update(scope='synthetic'))
        mutation('missing_branch_refused',lambda rows:rows[0]['audio'].pop('vae'))
        mutation('wrong_audio_filename_refused',lambda rows:rows[0]['audio']['input'].update(path='wrong.wav'))
        mutation('parent_escape_refused',lambda rows:rows[0]['audio']['input'].update(path='../wrong.wav'))
        mutation('missing_sha_refused',lambda rows:rows[0]['audio']['input'].update(sha256='bad'))
        mutation('wrong_samplerate_refused',lambda rows:rows[0]['audio']['input'].update(sample_rate=48000))
        mutation('wrong_support_refused',lambda rows:rows[0]['audio']['input'].update(common_prefix_frames=1323000))
        mutation('duplicate_attribute_refused',lambda rows:rows[0].update(attributes=['dark','dark']))
        mutation('wrong_group_refused',lambda rows:rows[0].update(group='Triple'))
        mutation('missing_prompt_refused',lambda rows:rows[0].update(prompt=''))
        mutation('wrong_val_fold_refused',lambda rows:rows[0].update(outer_fold=True),'val')
        mutation('wrong_val_attribute_coverage_refused',
                 lambda rows:rows[0].update(attributes=['dark','comp'],group='Double'),'val')
        reject('arbitrary_execution_kind_refused',lambda:bridge.load_plan('official_train'))
        # Prove both public entry points stop without any numerical/model import.
        before_modules=set(sys.modules)
        original_import=builtins.__import__
        forbidden={'torch','torchaudio','numpy','scipy','librosa','soundfile',
                   'b1_streaming_render','b1_streaming_scores','b1_memory_worker'}
        attempted=[]
        def importing(name,*args,**kwargs):
            if name.split('.')[0] in forbidden:
                attempted.append(name)
                raise AssertionError('Numerical import before scientific gate')
            return original_import(name,*args,**kwargs)
        original_open=builtins.open
        def opening(path,*args,**kwargs):
            if isinstance(path,(str,os.PathLike)) and Path(path).suffix.lower()=='.wav':
                raise AssertionError('Waveform read before scientific gate')
            return original_open(path,*args,**kwargs)
        with patch.object(builtins,'__import__',importing),patch.object(builtins,'open',opening):
            for kind in ('fixed_test','validation'):
                reject(kind+'_entry_refuses_before_runtime',
                       lambda kind=kind:bridge.require_execution_plan(kind))
        check('no_numerical_imports',not attempted and not (forbidden & set(sys.modules)))
        check('only_standard_library_added',not (forbidden & (set(sys.modules)-before_modules)))
        for pin in test['manifests']+test['gates']['evidence']:
            check('unchanged_pin_'+Path(pin['path']).name,artifact(pin['path'])==pin)
        # The original files are not edited to exercise committed-byte checks.
        real=bridge.subprocess.check_output
        def changed_index(args,*a,**kw):
            if args[:2]==['git','show'] and args[2].startswith(':'):return b'{}'
            return real(args,*a,**kw)
        with patch.object(bridge.subprocess,'check_output',changed_index):
            reject('staged_metadata_change_refused',lambda:bridge.committed_json(bridge.ROOT/'test_manifest.json'))
        def changed_head(args,*a,**kw):
            if args[:2]==['git','show'] and args[2].startswith('HEAD:'):return b'{}'
            return real(args,*a,**kw)
        with patch.object(bridge.subprocess,'check_output',changed_head):
            reject('worktree_metadata_change_refused',lambda:bridge.committed_json(bridge.ROOT/'test_manifest.json'))
        # Persist only metadata plans: paths are portable and audio stays local.
        put(dest/'test-plan.json',test);put(dest/'val-plan.json',val)
        result=dict(status='PASS_METADATA_AND_REFUSAL_ONLY',checks=checks,
            passed=len(checks),total=len(checks),official_test_samples=1400,official_test_sources=200,
            official_val_samples=64,official_val_sources=64,waveform_descriptions=5856,
            waveform_payload_reads=0,model_calls=0,official_scores=0,selection_trials=0,
            new_gpu_hours=0,execution_adapter_complete=False,gate_status='BLOCKED',
            limitations='No successful official execution or science gate has been demonstrated.')
    except BaseException as exc:
        result=dict(status='FAIL',checks=checks,passed=sum(c['passed'] for c in checks),total=len(checks),
            error_type=type(exc).__name__,error=redact(str(exc)),traceback=redact(traceback.format_exc()),
            waveform_payload_reads=0,model_calls=0,new_gpu_hours=0)
    result.update(utc=now(),wall_s=time.monotonic()-ctx['start'])
    put(dest/'result.json',result)
    record(ctx,'v16_official_plan_binding_audit',[p for p in sorted(dest.iterdir()) if p.is_file()],
           status=result['status'],split='official_metadata_only')
    print(json.dumps({k:v for k,v in result.items() if k not in ('checks','traceback')}))
    if result['status']=='FAIL':raise RuntimeError('Metadata binding audit failed; preserve receipt')


if __name__=='__main__':main()
