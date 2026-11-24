"""Record explicit v19 authorization, source-only amendment and watcher controls."""
import fcntl
import io
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

from common import OUT, artifact, now, read, stop
from close_validation import fresh
from test_v16_watch import WatchTests

V19 = OUT/'v19'


class V19WatchTests(WatchTests):
    def test_v19_dynamic_pid_wins_and_selected_stall(self):
        from v16_watch import write
        import time
        self.config.update(s2_auto_launch=False, use_legacy_s2_dispatch=False,
            process_registry='outputs/fixture/watch/v19-processes.json',
            progress_counters={'cstar':'outputs/fixture/selected/samples'})
        write(self.root/self.config['process_registry'], dict(processes={
            's2':dict(pid=12345, signature='s2-v19'),
            'cstar':dict(pid=12346, signature='cstar-v19')}))
        write(self.out/'watch/s2-dispatch.json', dict(pid=11, signature='old'))
        with patch('v16_watch.process_alive', return_value=True), patch('v16_watch.subprocess.Popen', side_effect=AssertionError('No launch')):
            self.assertEqual(self.watcher.snapshot()['pids']['s2'],12345)
            self.watcher.tick()
            self.watcher.state['changed_at']['cstar']=time.time()-2800
            self.watcher.tick()
        self.assertIn('STALL_cstar',self.watcher.state['events'])


def main():
    stop()
    V19.mkdir()
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='research-v5-panel'
    for path in [OUT/'local-only/watch/singleton.lock', OUT/'b1-official-fixed/.controller.lock',
                 OUT/'b1-official-validation/.controller.lock']:
        with path.open('a') as f:
            fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
    assert not (OUT/'b1-selected-test').exists()
    assert sorted(p.name for p in (OUT/'b1-official-analysis/attempts').iterdir())==['0000','0001']
    authorization=dict(utc=now(),U1=True,U2=True,source='Current user-supplied CODEX_PROMPT_v19 ALL-IN-ONE',
        historical_approval_quote='mình đồng ý hết',
        historical_approval_time_as_reported_by_user='2026-11-10T01:15Z',
        historical_quote_independently_verified=False,current_prompt_is_explicit_authorization=True,
        s2_official_attempts_authorized_in_v19=1,cstar_test_passes_authorized=1,
        cstar_label='EXPLORATORY',new_gpu_hours=0)
    fresh(V19/'authorization.json',authorization)
    old=read(OUT/'b1-official-analysis/binding.json')
    amended=json.loads(json.dumps(old));changes=[]
    for pin in amended['sources']:
        current=artifact(pin['path'])
        if pin!=current:
            changes.append(dict(before=dict(pin),after=current));pin.update(current)
    assert len(changes)==1 and changes[0]['after']['path']=='scripts/v16/b1_collected_evidence.py'
    paths=[p['path'] for p in old['sources'] if p['path']!='scripts/v16/b1_collected_evidence.py']
    frozen=read(Path('FROZEN_SELECTION_v18.json'))
    paths+= [p['path'] for p in frozen['implementations']]
    paths+=read(V19.parent/'v18/completion-boundaries.json')['checked_paths']
    paths=sorted(set(paths))
    assert not subprocess.check_output(['git','diff','7001cd5f','--',*paths])
    for pin in frozen['implementations']:
        assert artifact(pin['path'])==pin
    fresh(V19/'s2-old-binding.json',old)
    fresh(V19/'s2-amended-binding.json',amended)
    fresh(V19/'s2-binding-diff.json',dict(utc=now(),changes=changes,
        unchanged_paths=[artifact(p) for p in paths],scientific_diff_empty=True,
        controller_binding_identical=old['controller_binding']==amended['controller_binding'],
        parameters_identical=old['parameters']==amended['parameters'],
        original_binding=artifact(OUT/'b1-official-analysis/binding.json'),
        amended_binding=artifact(V19/'s2-amended-binding.json')))
    pins='\n'.join(f"| `{p['path']}` | `{p['sha256']}` | {'checker repair only' if p['path']==changes[0]['after']['path'] else 'unchanged'} |" for p in old['sources'])
    (Path('docs/v16/V19_S2_BINDING_DIAGNOSIS.md')).write_text('''# v19 S2 binding diagnosis

The original binding is an immutable JSON document whose sources include the
analysis entry point, checker, all statistics modules, report code and clipping
audit. Commit 3401e4a7 changed only b1_collected_evidence.py among these pins.
The v18 metadata preflight verified 39,200 request references and the alias
repair but never compared the proposed analysis binding with the retained one.
The resulting conflict was avoidable and occurred before numerical imports.

The first failure did enter collection verification and rejected three aliases;
the second failed before collection verification. The prompt's statement that
both failed before collection verification is imprecise. Neither completed any
group statistics. Stored per-sample scores already exist; no aggregate verdict
was produced. These distinctions do not change the explicit U1 authorization.

| Pinned file | Old SHA256 | Change in 3401e4a7 |
|---|---|---|
'''+pins+'\n\nEvidence: outputs/v16_20261108T162135Z/v19/s2-binding-diff.json.\n')
    (Path('docs/v16/S2_BINDING_AMENDMENT_v19.md')).write_text('''# v19 authorized analysis-binding amendment

U1 explicitly authorizes one third S2 attempt. Preserve both old attempts and
the old binding snapshot. The only amended binding field is the checker source
SHA256 after the already-committed content-addressed alias repair. All other
sources, controller identity, parameters, tables, gates, environment, 23 groups,
1,000 resamples, seed 20261108, 4,600 Holm slots, comparators, criteria and
tolerances remain byte-identical. No score or scientific implementation changes.

Commit this document and the exact before/after binding evidence before applying
the amendment under the fixed-controller lock. Then commit the amended binding.
Preflight must execute prepare_analysis and full verify_collection, check all
immutable output identities and runtime/storage pins, and test the unchanged
entry point end to end on invented data. No official numerical analysis begins
until the successful receipts are committed. No fourth attempt is authorized.

Machine diff: `outputs/v16_20261108T162135Z/v19/s2-binding-diff.json`.
''')
    config=read(Path('tools/v16_watch_config.json'))
    config.update(processes={},s2_auto_launch=False,blind_s2_results=True,
        use_legacy_s2_dispatch=False,resume_document='docs/v16/RESUME_v19.txt',
        process_registry=str(OUT/'watch/v19-processes.json'),
        progress_counters={'cstar':str(OUT/'local-only/b1-selected-test/samples')})
    Path('tools/v16_watch_config.json').write_text(json.dumps(config,indent=2)+'\n')
    fresh(OUT/'watch/v19-processes.json',dict(processes={}))
    log=io.StringIO();test=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(V19WatchTests))
    fresh(V19/'watcher-controls.json',dict(utc=now(),status='PASS' if test.wasSuccessful() else 'FAIL',
        tests=test.testsRun,output=log.getvalue(),sources=[artifact('tools/v16_watch.py'),artifact('tools/v16_watch_config.json'),artifact(__file__)],
        official_scores_read=False,metric_calls=0,new_gpu_hours=0))
    assert test.wasSuccessful(),log.getvalue()
    resume='Resume SC203 v19. Read docs/v16/HANDOFF_v19.md, docs/v16/WATCH_STATUS.md and docs/v16/watch/WAKE_CODEX_* flags, then continue CODEX_PROMPT_v19 ALL-IN-ONE from the first unfinished step until §7 holds. U1 and U2 are already approved. Do not duplicate running PIDs; never launch a second official S2 run or a second C* test pass; restart the watcher only if dead.\n'
    Path('docs/v16/RESUME_v19.txt').write_text(resume)
    Path('docs/v16/HANDOFF_v19.md').write_text('# v19 active handoff\n\n'+now()+'''\n\nU1 and U2 are explicitly authorized by the current v19 prompt. Remote was already
7001cd5f; pull was fast-forward/no-op. No root STOP or live controller/watcher.
Binding diagnosis and exact checker-only amendment are prepared; watcher fixture
controls pass. Commit this checkpoint before restarting watcher or applying the
binding amendment. Archive the old clean watcher stop flag/state before restart;
keep auto-launch disabled. No v19 official S2 or C* attempt has begun. Next:
amend binding under lock, full preflight plus synthetic end-to-end S2, commit
receipts, run official S2 once. C* may start only after Part A ends. Every frozen
implementation must remain unchanged. No GPU/Kaggle work.\n''')
    Path('docs/v16/V19_PROGRESS.md').write_text('# v19 progress\n\n| UTC | Part/step | Count/rate/ETA | Errors |\n|---|---|---|---|\n'+f'| {now()} | Setup and binding diagnosis | Official attempts 0; rate/ETA not applicable | No new execution error; previous binding conflict diagnosed |\n')
    with Path('docs/v16/OPERATIONAL_DEVIATIONS.md').open('a') as f:
        f.write('\n## v19 authorized binding amendment and watcher restart — '+now()+'''\n\nU1 authorizes exactly one third S2 attempt; U2 authorizes one frozen C* pass
after Part A ends. The checker-only analysis-binding amendment is diagnosed in
V19_S2_BINDING_DIAGNOSIS.md and machine-diffed in v19/s2-binding-diff.json.
The watcher was cleanly stopped at the end of v18. Restart it once after archiving
that stop flag; S2/C* auto-launch remains disabled. The v19 metadata registry
overrides obsolete S2 dispatch PIDs and watches selected-sample progress; fixture
controls verify no launch and exit/stall/disk behavior. No scientific binding,
threshold, model, score, trial or GPU allocation changed.\n''')
    print(json.dumps(dict(status='READY',watcher_tests=test.testsRun,binding_changes=len(changes))))


if __name__=='__main__':main()
