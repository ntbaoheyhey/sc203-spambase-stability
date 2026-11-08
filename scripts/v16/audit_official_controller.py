"""Exercise the real refusal boundary and durable journal without audio/models."""
from common import *
import builtins
import copy
import sys
import traceback
from unittest.mock import patch
import b1_official_controller as controller
import b1_official_plan as bridge


def main():
    phase = 'official-controller-refusal-audit'
    ctx = launch(phase, __file__, device='metadata-only', parameters=dict(
        official_audio_reads=0, model_calls=0, metric_calls=0, new_gpu_hours=0,
        successful_official_execution_claimed=False))
    dest = OUT / phase
    dest.mkdir()
    put(dest / 'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        sources=[artifact(controller.__file__), artifact(bridge.__file__), artifact(__file__)]))
    checks, result = [], {}

    def check(name, value):
        checks.append(dict(name=name, passed=bool(value)))
        if not value:
            raise AssertionError(name)

    def reject(name, action, contains=None, types=(ValueError, RuntimeError)):
        try:
            action()
        except types as exc:
            check(name, contains is None or contains in str(exc))
        else:
            check(name, False)

    try:
        roots = (controller.RUN_ROOT, controller.LOCAL_ROOT)
        check('official_run_does_not_exist_before', all(not p.exists() for p in roots))
        plan = bridge.load_plan('fixed_test')
        check('real_gate_remains_blocked', plan['gates']['status'] == 'BLOCKED')
        fake_binding = dict(plan=plan, sources=[])  # Metadata only; no execution permission.
        forbidden = {'numpy', 'scipy', 'torch', 'torchaudio', 'librosa', 'soundfile',
                     'b1_streaming_render', 'b1_streaming_scores', 'b1_clap_runtime',
                     'pq_baseline_audit'}
        attempted, writes, audio = [], [], []
        real_import = builtins.__import__
        real_open = Path.open

        def importing(name, *args, **kwargs):
            if name.split('.')[0] in forbidden:
                attempted.append(name)
                raise AssertionError('Model/numerical import before gate')
            return real_import(name, *args, **kwargs)

        def opening(path, mode='r', *args, **kwargs):
            if path.suffix.lower() == '.wav':
                audio.append(str(path))
                raise AssertionError('Official waveform read before gate')
            if any(c in mode for c in 'wax+'):
                writes.append(str(path))
                raise AssertionError('Output write before gate')
            return real_open(path, mode, *args, **kwargs)

        def mkdir(path, *args, **kwargs):
            writes.append(str(path))
            raise AssertionError('Output directory before gate')

        with patch.object(builtins, '__import__', importing), patch.object(Path, 'open', opening), \
                patch.object(Path, 'mkdir', mkdir):
            reject('prepare_refuses_original_evidence', controller.prepare,
                   contains='B1_OFFICIAL_GATE_CLOSED')
            reject('run_refuses_original_evidence', controller.run,
                   contains='B1_OFFICIAL_GATE_CLOSED')
            reject('private_numeric_entry_cannot_bypass_gate',
                   lambda: controller._numeric_run(fake_binding, 1),
                   contains='Scientific gate evidence changed')
            injected = copy.deepcopy(fake_binding)
            injected['plan']['gates']['status'] = 'PASS'
            injected['plan']['gates']['failures'] = []
            reject('caller_PASS_cannot_bypass_real_receipt',
                   lambda: controller._numeric_run(injected, 1),
                   contains='Scientific gate evidence changed')
            for value in (True, 0, -1, 1401, 1.5, '1'):
                reject('invalid_batch_' + repr(value), lambda value=value: controller.run(value),
                       types=(ValueError,))
        check('zero_model_or_numerical_imports', not attempted and not (forbidden & set(sys.modules)))
        check('zero_output_write_attempts', not writes)
        check('zero_waveform_read_attempts', not audio)
        # An actual child process invokes the public CLI; it also must fail closed.
        run = subprocess.run([sys.executable, 'scripts/v16/b1_official_controller.py'],
                             capture_output=True, text=True)
        decoded = json.loads(run.stdout)
        check('public_CLI_exit3_refusal', run.returncode == 3 and
              decoded['status'] == 'REFUSED_OR_FAILED' and 'B1_OFFICIAL_GATE_CLOSED' in decoded['error'])
        check('public_CLI_retains_all_three_failures', all(
            value in decoded['error'] for value in ('Step0', 'external_scalar_parity', 'external_PQ_parity')))
        check('official_run_does_not_exist_after', all(not p.exists() for p in roots))
        put(dest / 'cli-refusal.json', decoded)
        for option in ('--allow-failed-gates', '--output', '--sample-id', '--scope'):
            run = subprocess.run([sys.executable, 'scripts/v16/b1_official_controller.py', option, 'x'],
                                 capture_output=True, text=True)
            check('no_override_option_' + option, run.returncode == 2 and 'unrecognized arguments' in run.stderr)

        # Journal-only fixtures are never official run roots, sources or scores.
        fixtures = dest / 'journal-fixtures'
        fixtures.mkdir()
        path = fixtures / 'one.json'
        value = dict(kind='journal_control_only', values=[1, 2, 3])
        controller.atomic_document(path, value)
        original = path.read_bytes()
        controller.atomic_document(path, value)
        check('completed_document_reopens_without_change', path.read_bytes() == original)
        reject('completed_document_cannot_be_replaced',
               lambda: controller.atomic_document(path, dict(value, values=[0])))
        check('rejected_replacement_preserves_original', path.read_bytes() == original)
        target = fixtures / 'recovered.json'
        pending = target.with_name('.pending-' + target.name)
        pending.write_bytes(original)
        controller.atomic_document(target, value)
        check('completed_pending_write_recovers_exactly', target.read_bytes() == original and not pending.exists())
        target = fixtures / 'ambiguous.json'
        pending = target.with_name('.pending-' + target.name)
        pending.write_bytes(b'{"interrupted":true}\n')
        reject('different_pending_write_refused', lambda: controller.atomic_document(target, value))
        check('ambiguous_pending_retained', not target.exists() and pending.exists())
        check('controller_source_unchanged', artifact(controller.__file__) == read(dest / 'intent.json')['sources'][0])
        result = dict(status='PASS_REFUSAL_AND_JOURNAL_ONLY', checks=checks,
            passed=len(checks), total=len(checks), waveform_payload_reads=0, model_calls=0,
            official_scores=0, selection_trials=0, new_gpu_hours=0,
            original_gates_unchanged=True, official_execution_verified=False,
            limitation='No permitted numerical path or runtime parity has been demonstrated.')
    except BaseException as exc:
        result = dict(status='FAIL', checks=checks, passed=sum(c['passed'] for c in checks), total=len(checks),
                      error=redact(str(exc)), traceback=redact(traceback.format_exc()))
    result.update(utc=now(), wall_s=time.monotonic()-ctx['start'])
    put(dest / 'result.json', result)
    record(ctx, 'v16_official_controller_refusal_audit',
           [p for p in dest.rglob('*') if p.is_file()], status=result['status'],
           split='metadata_and_journal_only')
    print(json.dumps({k:v for k,v in result.items() if k not in ('checks', 'traceback')}))
    if result['status'] == 'FAIL':
        raise RuntimeError('Controller audit failed; preserve receipts')


if __name__ == '__main__':
    main()
