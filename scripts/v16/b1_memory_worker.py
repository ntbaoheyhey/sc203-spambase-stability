"""Pinned model-runtime worker. Only JSON crosses the process boundary."""
import contextlib
import json
import os
import resource
import sys
import traceback

WIRE = sys.stdout


def send(value):
    WIRE.write(json.dumps(value, allow_nan=False, separators=(',', ':'))+'\n')
    WIRE.flush()


def receive():
    line = sys.stdin.readline()
    if not line:
        raise EOFError('Controller disconnected; preserve all existing intents')
    return json.loads(line)


class RemoteBudget:
    def request(self, operation, **arguments):
        send(dict(type='budget', operation=operation, arguments=arguments))
        result = receive()
        if not result.get('ok'):
            raise RuntimeError('Controller budget refused: '+result.get('error', 'unknown'))
        return result.get('value')

    def before_write(self, category, path, upper_bytes):
        return self.request('before_write', category=category, path=str(path), upper_bytes=upper_bytes)

    def audit(self):
        return self.request('audit')


def main():
    # Released predictor logs cannot mix with the JSON response stream.
    with contextlib.redirect_stdout(sys.stderr):
        from common import artifact, read, redact
        # Match the original scored fixture's import order and runtime fingerprint.
        import torch
        from threadpoolctl import threadpool_limits
        from b1_memory_selection import MemorySelection
        from pq_baseline_audit import prepare_model
        from b1_budgeted_selection import BudgetMemorySelection, MemoryProvider
        from b1_selection_transform import SelectionConfig
        import optuna
        limits = threadpool_limits(limits=2)
        torch.set_num_threads(2)
        torch.manual_seed(20261108)
        os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
        engine, provider = None, None
        try:
            while True:
                request = receive()
                try:
                    op = request['operation']
                    if op == 'initialize':
                        if engine is not None or request['scope'] != 'synthetic':
                            raise RuntimeError('Single generated-fixture initialization required')
                        fixture = read(request['fixture'])
                        predictor, model = prepare_model()
                        budget = RemoteBudget()
                        engine = BudgetMemorySelection(request['execution'], rows=fixture['rows'],
                            paths=fixture['paths'], input_pins=fixture['input_pins'], predictor=predictor,
                            model_coverage=model, support_frames=131072, scope='synthetic', budget=budget)
                        provider = MemoryProvider(engine, rows=request['rows'], identities=request['aliases'],
                            directory=request['provider_directory'], budget=budget)
                        value = dict(runtime=engine.runtime, pins=provider.pins, binding=provider.binding,
                                     worker=artifact(__file__), optuna=optuna.__version__, packages=engine.packages)
                    elif op == 'score':
                        if provider is None:
                            raise RuntimeError('Worker not initialized')
                        value = provider(request['rows'], SelectionConfig(**request['config']),
                                         request['pins'], request['runtime'])
                    elif op == 'retain':
                        value = engine.retain(request['directory'], request['sample_id'], request['branch'],
                                              SelectionConfig(**request['config']))
                    elif op in ('stats', 'close'):
                        value = dict(metric_calls=engine.metric_calls if engine else 0,
                            renders=engine.renders if engine else 0,
                            provider_calls=provider.calls if provider else [],
                            peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
                    else:
                        raise ValueError('Unknown bounded worker operation')
                    send(dict(type='result', ok=True, value=value))
                    if op == 'close':
                        break
                except BaseException as exc:
                    send(dict(type='result', ok=False, error_type=type(exc).__name__,
                              error=redact(str(exc)), traceback=redact(traceback.format_exc())))
                    # Never retry an ambiguous model operation inside the worker.
                    break
        finally:
            if engine is not None:
                engine.close()


if __name__ == '__main__':
    main()
