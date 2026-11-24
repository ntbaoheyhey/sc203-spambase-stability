"""Authorized continuation of attempt 0000; no new pass or analysis entry point."""
import fcntl
import json
import os
from pathlib import Path
import resource
import time
import traceback

from common import OUT, artifact, now, read, redact, stop
from metadata import committed, fresh

ROOT = OUT/'b1-selected-test'
LOCAL = OUT/'local-only/b1-selected-test'
DEST = OUT/'v20a'
RUN = DEST/'restart-01'
PENDING = '1971212_deg7'


def prepare_directory(path, spec):
    """Only the expressly authorized original intent can be continued once."""
    from b1_official_controller import atomic_document
    from b1_selected_execution import capacity
    capacity()
    if path.exists():
        original = read(OUT/'v19/user-stop/result.json')['pending_renders'][0]
        if (path.name != PENDING or sorted(p.name for p in path.iterdir()) != ['intent.json']
                or artifact(path/'intent.json') != original['intent']
                or read(path/'intent.json')['specification'] != spec):
            raise RuntimeError('Unapproved or changed incomplete render; no replay')
        fresh(RUN/'render-continuation-intent.json', dict(utc=now(), sample_id=PENDING,
            original_intent=original['intent'], same_pass=True, authorized_once=True,
            authorization=artifact('docs/v20/AUTHORIZATION.md')))
    else:
        path.mkdir(parents=True)
        atomic_document(path/'intent.json', dict(utc=now(), specification=spec))


def renderer_class(frozen):
    """Keep the frozen rendering method except its authorized directory guard.

    Extract only the nested renderer class, never execute the legacy run().
    Its DSP, export, reference and reuse statements are byte-for-byte inherited.
    The three directory-creation statements are replaced with the narrow guard
    above; the original source file remains untouched and hash-verified.
    """
    import ast
    import copy
    from b1_streaming_render import StreamingFixedRender
    from b1_val_score_cache import hash_value
    from b1_selected_transfer import apply_frozen
    from b1_execution import write_pcm
    from lossless_float_archive import write_archive, decode_verified
    from b1_official_controller import atomic_document
    from b1_selected_execution import capacity
    source = Path('scripts/v16/b1_selected_execution.py')
    expected = next(p for p in frozen.document['implementations'] if p['path'] == str(source))
    if artifact(source) != expected:
        raise RuntimeError('Frozen executor source differs')
    tree = ast.parse(source.read_text())
    cls = next(n for n in ast.walk(tree) if isinstance(n, ast.ClassDef) and n.name == 'SelectedRenderer')
    original = copy.deepcopy(cls)
    method = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == 'sample')
    start = next(i for i,n in enumerate(method.body)
        if isinstance(n,ast.If) and ast.unparse(n.test) == 'path.exists()')
    # The exact four statements from the pinned executor are the entire amendment.
    before = method.body[start:start+4]
    expected_guard = ast.parse("if path.exists(): raise RuntimeError('Ambiguous selected-render intent; no repeat')\ncapacity()\npath.mkdir(parents=True)\natomic_document(path/'intent.json',dict(utc=now(),specification=spec))").body
    if ast.dump(ast.Module(body=before,type_ignores=[]),include_attributes=False) != ast.dump(ast.Module(body=expected_guard,type_ignores=[]),include_attributes=False):
        raise RuntimeError('Unexpected frozen renderer guard; refuse adaptation')
    method.body[start:start+4] = ast.parse('prepare_directory(path, spec)').body
    amended = copy.deepcopy(cls)
    restored_method = next(n for n in amended.body if isinstance(n,ast.FunctionDef) and n.name == 'sample')
    restored_method.body[start:start+1] = before
    assert ast.dump(amended,include_attributes=False) == ast.dump(original,include_attributes=False)
    scope = dict(frozen=frozen, StreamingFixedRender=StreamingFixedRender, hash_value=hash_value,
        apply_frozen=apply_frozen, write_pcm=write_pcm, write_archive=write_archive,
        decode_verified=decode_verified, atomic_document=atomic_document, capacity=capacity,
        prepare_directory=prepare_directory, artifact=artifact, read=read, OUT=OUT, now=now)
    module = ast.fix_missing_locations(ast.Module(body=[cls],type_ignores=[]))
    exec(compile(module, str(source)+' [v20a directory guard only]', 'exec'), scope)
    return scope['SelectedRenderer']


def main():
    stop()
    failure=read(DEST/'result.json')
    assert failure['status']=='STOPPED_V20A' and failure['new_metric_results']==0
    assert failure['error']=='A verified committed official freeze is required'
    assert read(DEST/'restart-diagnosis.json')['status']=='DIAGNOSED_PRE_METRIC_RESTART_ONCE'
    assert not (RUN/'continuation-intent.json').exists()
    # Acquire both original controller locks before imports or durable launch.
    locks = []
    for path in (OUT/'v19/.selected-launch.lock', ROOT/'.lock'):
        lock = path.open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(lock)
    assert sorted(p.name for p in (ROOT/'attempts').iterdir()) == ['0000']
    preflight = read(DEST/'canonical-preflight.json')
    assert preflight['status'] == 'PASS' and preflight['completed_samples'] == 972
    original = read(OUT/'v19/user-stop/result.json')
    for key in ('inner_result','scoring_result','evidence_index'):
        assert artifact(original[key]['path']) == original[key]
    index = read(original['evidence_index']['path'])
    for entry in index['samples']:
        for key in ('result','seal'):assert artifact(entry[key]['path']) == entry[key]
    for entry in index['metric_requests']:
        for pin in entry.values():assert artifact(pin['path']) == pin
    sources = [committed(p) for p in (__file__,'scripts/v20/audit_cstar.py',
        DEST/'restart-diagnosis.json','docs/v20/AUTHORIZATION.md','docs/v20/CONTINUE.md','docs/v16/OPERATIONAL_DEVIATIONS.md',
        DEST/'canonical-preflight.json')]
    fresh(RUN/'continuation-intent.json',dict(utc=now(),pid=os.getpid(),sources=sources,
        attempt='0000',same_pass=True,selected_test_passes=1,initial_samples=972,
        remaining_samples=428,original_intent=artifact(OUT/'v19/selected-official-intent.json'),
        original_stop=artifact(OUT/'v19/user-stop/result.json'),device='cpu',automatic_restart=False))
    start=time.monotonic();cpu=time.process_time()
    engine=renderer=limits=None
    outcome=None
    try:
        import torch
        from threadpoolctl import threadpool_limits
        from v18_freeze import V18Freeze,install
        from b1_streaming_scores import StreamingScores,numeric_runtime
        from b1_selected_execution import capacity
        from b1_selected_evidence import reuse_fixed,verify_sample
        from b1_val_score_cache import hash_value
        from b1_official_controller import atomic_document
        from pq_baseline_audit import prepare_model
        from b1_clap_runtime import load_clap_v2
        limits=threadpool_limits(limits=2);torch.set_num_threads(2);torch.manual_seed(20261108)
        os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
        install()  # Same v19 compatibility registration required by apply_frozen.
        frozen=V18Freeze();capacity()
        binding=read(ROOT/'binding.json');runtime=read(ROOT/'runtime.json')
        assert binding['freeze']==frozen.pin and binding['test_manifest_sha256']==hash_value(frozen.rows)
        renderer=renderer_class(frozen)(LOCAL/'renders',manifest=frozen.rows,
            support_frames=frozen.value['support_frames'],scope='official_test')
        predictor,pq=prepare_model();clap,clap_pin=load_clap_v2()
        canonical=read(frozen.canonical['path'])
        assert numeric_runtime()==canonical['numeric'] and pq==canonical['pq'] and clap_pin==canonical['clap']
        engine=StreamingScores(LOCAL/'scores',renderer=renderer,predictor=predictor,
            pq_coverage=pq,clap=clap,clap_coverage=clap_pin)
        assert engine.binding==runtime['scorer']
        def cached(kind,audio,clean=None,attributes=()):
            reused=reuse_fixed(kind,audio,clean,attributes,engine.binding,
                OUT/'local-only/b1-official-fixed/scores')
            return reused if reused is not None else engine.cached(kind,audio,clean,attributes)
        old={r['sample_id']:r for r in index['samples']}
        outputs=[];new_samples=0
        for row in frozen.rows:
            stop();frozen.verify();sid=row['sample_id']
            path=LOCAL/'samples'/(sid+'.json');seal=LOCAL/'samples'/(sid+'-complete.json')
            if sid in old:
                assert artifact(path)==old[sid]['result'] and artifact(seal)==old[sid]['seal']
                outputs.append(old[sid]['result'])
                continue
            if path.exists() or seal.exists():
                raise RuntimeError('Unindexed sample exists; no automatic replay')
            capacity();rendered=renderer.sample(sid)
            audio,clean=rendered['audio'],rendered['clean']
            scalar,sp,_=cached('scalar_pq',audio,clean,row['attributes'])
            extra,xp,_=cached('supplementary',audio,clean)
            vector,vp,_=cached('embedding',audio)
            values={k:scalar[k] for k in ('ssim','pq','kl_x1000')}
            values.update(extra);values.update(scalar['attributes'])
            saved=dict(sample_id=sid,source_id=row['source_id'],sample_sha256=hash_value(row),
                freeze=frozen.pin,scores=values,embedding=vector,
                evidence=[sp,xp,vp,artifact(LOCAL/'renders/selected'/sid/'result.json')])
            atomic_document(path,saved)
            verify_sample(saved,row,frozen.pin,engine.binding,LOCAL/'renders/selected'/sid/'result.json',
                [LOCAL/'scores',OUT/'local-only/b1-official-fixed/scores'],clean)
            atomic_document(seal,dict(result=artifact(path)))
            outputs.append(artifact(path));new_samples+=1
            print(json.dumps(dict(utc=now(),completed=len(outputs),new_samples=new_samples,
                expected=1400,metric_calls=engine.calls)),flush=True)
        assert new_samples==428 and len(outputs)==1400
        atomic_document(ROOT/'collection.json',dict(scope='official_test',freeze=frozen.pin,
            samples=1400,sources=200,results=outputs,manifest_sha256=hash_value(frozen.rows)))
        from audit_cstar import audit
        verified=audit()
        fresh(RUN/'audit.json',verified)
        outcome=dict(status='SELECTED_SCORES_COMPLETE_ANALYSIS_PENDING',attempt='0000',same_pass=True,
            selected_test_passes=1,initial_samples=972,completed_samples=1400,new_samples=428,
            collection=artifact(ROOT/'collection.json'),metadata_audit=artifact(RUN/'audit.json'),
            metric_calls=engine.calls,scientific_label='EXPLORATORY',scientific_verdict=None,
            note='no C* criteria analysis yet; it is done by S2-lite in v20b')
    except BaseException as exc:
        outcome=dict(status='STOPPED_V20A',error=redact(str(exc)),traceback=redact(traceback.format_exc()),
            automatic_restart=False,scientific_verdict=None,attempt='0000',same_pass=True,
            completed_samples=len(list((LOCAL/'samples').glob('*-complete.json'))),
            new_metric_results=len(list((LOCAL/'scores').glob('*/*/result.json')))-2916)
        for flag in (Path('STOP'),OUT/'watch/STOP_WATCHER'):
            if not flag.exists():fresh(flag,'v20a operational failure; stop and report\n')
    finally:
        for value in (engine,renderer):
            if value is not None:value.close()
        if limits is not None:limits.restore_original_limits()
        children=resource.getrusage(resource.RUSAGE_CHILDREN)
        elapsed_cpu=time.process_time()-cpu+children.ru_utime+children.ru_stime
        outcome.update(utc=now(),wall_seconds=time.monotonic()-start,
            continuation_cpu_seconds_lower_bound=elapsed_cpu,
            prior_cpu_seconds_lower_bound=8166.51456,
            total_cpu_seconds_lower_bound=8166.51456+elapsed_cpu,new_gpu_hours=0)
        fresh(RUN/'result.json',outcome)
        for lock in reversed(locks):fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
    print(json.dumps(outcome),flush=True)
    if outcome['status']=='STOPPED_V20A':raise SystemExit(1)


if __name__=='__main__':main()
