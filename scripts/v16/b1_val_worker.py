"""Pinned official-validation model process; no test scores or aliases accepted."""
import contextlib
import json
import os
import resource
import sys
import traceback
from pathlib import Path

# Match the existing fixed controller's local package lookup in this child.
# No installed dependency or numerical setting changes.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'src'))

WIRE = sys.stdout


def send(value):
    WIRE.write(json.dumps(value, allow_nan=False, separators=(',',':'))+'\n')
    WIRE.flush()


def receive():
    line = sys.stdin.readline()
    if not line:
        raise EOFError('Controller disconnected; keep all durable intents')
    return json.loads(line)


class RemoteBudget:
    def request(self, operation, **arguments):
        send(dict(type='budget', operation=operation, arguments=arguments))
        result = receive()
        if not result.get('ok'):
            raise RuntimeError('Validation budget refused: '+result.get('error','unknown'))
        return result.get('value')

    def before_write(self, category, path, upper_bytes):
        return self.request('before_write', category=category, path=str(path), upper_bytes=upper_bytes)

    def audit(self):
        return self.request('audit')


def main():
    with contextlib.redirect_stdout(sys.stderr):
        from common import artifact, read, redact
        from b1_val_protocol import require_plan, committed_sources, verify_sources, LOCAL, ROOT
        request = receive()
        if request.get('operation') != 'initialize' or request.get('scope') != 'official_val':
            raise RuntimeError('Original official-val initialization required')
        plan = require_plan()
        sources = committed_sources()
        if request.get('sources') != sources:
            raise RuntimeError('Parent/worker implementation differs')
        # Match the audited Torch-first numerical runtime, before model loading.
        import torch
        from threadpoolctl import threadpool_limits
        from b1_val_provider import BudgetMemorySelection, OfficialProvider
        from b1_selection_transform import SelectionConfig
        from pq_baseline_audit import prepare_model
        from b1_streaming_scores import numeric_runtime
        from b1_frozen_test import atomic_json
        import optuna
        limits = threadpool_limits(limits=2)
        torch.set_num_threads(2)
        torch.manual_seed(20261108)
        os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
        engine = provider = None
        try:
            predictor, model = prepare_model()
            from common import OUT
            canonical = read(OUT/'canonical-runtime-audit-v2/runtime.json')
            if numeric_runtime() != canonical['numeric'] or model != canonical['pq']:
                raise RuntimeError('Validation numerical runtime differs from canonical audit')
            budget = RemoteBudget()
            engine = BudgetMemorySelection(LOCAL/'execution', rows=plan['selection_rows'],
                paths=plan['paths'], input_pins=plan['input_pins'], predictor=predictor,
                model_coverage=model, support_frames=plan['support_frames'], scope='official_val', budget=budget)
            provider = OfficialProvider(engine, directory=LOCAL/'provider-lineage', budget=budget, sources=sources)
            send(dict(type='result', ok=True, value=dict(runtime=engine.runtime, pins=provider.pins,
                binding=provider.binding, worker=artifact(__file__), optuna=optuna.__version__, packages=engine.packages)))
            while True:
                request = receive()
                try:
                    verify_sources(sources)
                    op = request['operation']
                    if op == 'score':
                        if not (ROOT/'memory-runtime-control.json').exists():
                            raise RuntimeError('Actual common-prefix memory/file control required')
                        control = read(ROOT/'memory-runtime-control.json')
                        if control['status'] != 'PASS' or control['runtime'] != engine.runtime:
                            raise RuntimeError('Memory/file control is invalid')
                        value = provider(request['rows'], SelectionConfig(**request['config']),
                            request['pins'], request['runtime'])
                    elif op == 'control':
                        path = ROOT/'memory-runtime-control.json'
                        if path.exists():
                            value = read(path)
                            if value['runtime'] != engine.runtime or value['status'] != 'PASS':
                                raise RuntimeError('Stored memory control differs')
                        else:
                            # One fixed val baseline; no B1 candidate and no trial allocated.
                            from b1_val_score_cache import hash_value
                            from b1_val_memory import pcm_buffer
                            from upstream_runtime import scalar
                            import hashlib
                            row = plan['selection_rows'][0]
                            config = SelectionConfig('B1-0', 0., 1, 1, 30)
                            vals, rendered, metric, called = engine.evaluate(row, 'S', config)
                            raw, decoded = pcm_buffer(engine.load(row['sample_id'], 'S'))
                            wav = LOCAL/'memory-control-prefix.wav'
                            if wav.exists() or (ROOT/'memory-control-intent.json').exists():
                                raise RuntimeError('Ambiguous prior direct control; inspect before resuming')
                            budget.before_write('validation', wav, len(raw))
                            wav.write_bytes(raw)
                            atomic_json(ROOT/'memory-control-intent.json', dict(sample_id=row['sample_id'],
                                audio=artifact(wav), runtime=engine.runtime, sources=sources))
                            direct = predictor.forward([dict(path=str(wav))])[0]
                            base = scalar(decoded, engine.load(row['sample_id'], 'C'), row['attributes'])
                            identity = [engine.evaluate(row,b,config) for b in ('B1-0','B1-C')]
                            checks = dict(pcm=hashlib.sha256(raw).hexdigest()==rendered['pcm_sha256'],
                                pq=abs(float(direct['PQ'])-vals['pq'])<=1e-6*max(abs(vals['pq']),1e-12),
                                scalar=base['ssim']==vals['ssim'] and base['kl_x1000']/1000==vals['kl'] and
                                    all(base[a]==vals['errors'][a] for a in row['attributes']),
                                zero_effect=all(r[0]==vals and r[1]==rendered and not r[3] for r in identity))
                            value = dict(status='PASS' if all(checks.values()) else 'FAIL', checks=checks,
                                sample_id=row['sample_id'], runtime=engine.runtime, sources=sources,
                                original_metric=artifact(metric), direct_PQ=float(direct['PQ']),
                                memory_PQ=vals['pq'], new_memory_calls=int(called), direct_PQ_calls=1,
                                real_trials=0, test_audio_read=False, candidate_scored=False)
                            atomic_json(path, value)
                            if value['status'] != 'PASS':
                                raise RuntimeError('Actual memory/file identity control failed')
                    elif op == 'retain':
                        value = engine.retain(request['directory'], request['sample_id'], request['branch'],
                            SelectionConfig(**request['config']))
                    elif op in ('stats','close'):
                        value = dict(metric_calls=engine.metric_calls, renders=engine.renders,
                            provider_calls=provider.calls, peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
                    else:
                        raise ValueError('Unknown validation operation')
                    send(dict(type='result', ok=True, value=value))
                    if op == 'close':
                        break
                except BaseException as exc:
                    send(dict(type='result', ok=False, error_type=type(exc).__name__,
                        error=redact(str(exc)), traceback=redact(traceback.format_exc())))
                    break
        except BaseException as exc:
            send(dict(type='result', ok=False, error_type=type(exc).__name__,
                error=redact(str(exc)), traceback=redact(traceback.format_exc())))
        finally:
            if engine is not None:
                engine.close()
            limits.restore_original_limits()


if __name__ == '__main__':
    main()
