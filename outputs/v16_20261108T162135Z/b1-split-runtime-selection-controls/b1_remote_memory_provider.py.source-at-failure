"""Keep selection and model environments distinct and resource-check both writers."""
import json
import selectors
import subprocess
from dataclasses import asdict
from pathlib import Path

from common import artifact, stop


class RemoteMemoryProvider:
    def __init__(self, *, budget, directory, fixture, execution, rows, aliases):
        self.budget = budget
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.source = artifact('scripts/v16/b1_memory_worker.py')
        log = self.directory/'worker.log'
        budget.before_write('validation', log, 2**20)
        self.log = log.open('x')
        self.process = subprocess.Popen(['.qa/v14-device/bin/python', '-u', self.source['path']],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.log, text=True, bufsize=1)
        self.selector = selectors.DefaultSelector()
        self.selector.register(self.process.stdout, selectors.EVENT_READ)
        self.failed = False
        try:
            ready = self.request('initialize', scope='synthetic', fixture=str(fixture), execution=str(execution),
                provider_directory=str(self.directory/'lineage'), rows=rows, aliases=aliases)
            if ready['worker'] != self.source:
                raise RuntimeError('Worker code changed after launch')
            self.runtime, self.pins, self.binding = ready['runtime'], ready['pins'], ready['binding']
            self.worker_optuna = ready['optuna']
            self.metric_packages = ready['packages']
        except BaseException:
            self.close()
            raise

    def request(self, operation, **arguments):
        stop()
        if self.failed or self.process.poll() is not None or artifact(self.source['path']) != self.source:
            raise RuntimeError('Worker unavailable or implementation changed; no automatic retry')
        self.process.stdin.write(json.dumps(dict(operation=operation, **arguments), allow_nan=False)+'\n')
        self.process.stdin.flush()
        while True:
            if not self.selector.select(timeout=60):
                self.failed = True
                raise TimeoutError('Worker silent for 60 seconds; inspect durable receipts before resuming')
            line = self.process.stdout.readline()
            if not line:
                self.failed = True
                raise RuntimeError('Worker disconnected; no automatic score retry')
            response = json.loads(line)
            if response.get('type') == 'budget':
                try:
                    name = response['operation']
                    if name not in ('before_write', 'audit'):
                        raise ValueError('Unknown budget request')
                    value = getattr(self.budget, name)(**response['arguments'])
                    reply = dict(ok=True, value=value)
                except BaseException as exc:
                    reply = dict(ok=False, error=type(exc).__name__)
                self.process.stdin.write(json.dumps(reply, allow_nan=False)+'\n')
                self.process.stdin.flush()
            elif response.get('type') == 'result':
                if not response.get('ok'):
                    self.failed = True
                    raise RuntimeError('Model worker failed: '+response.get('error', 'unknown'))
                return response['value']
            else:
                self.failed = True
                raise RuntimeError('Invalid worker protocol')

    def __call__(self, rows, config, pins, runtime):
        return self.request('score', rows=rows, config=asdict(config), pins=pins, runtime=runtime)

    def close(self):
        if not hasattr(self, 'process'):
            return
        if self.process.poll() is None and not self.failed:
            try:
                self.request('close')
            except BaseException:
                self.failed = True
        if self.process.poll() is None:
            try:
                self.process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.process.terminate()  # Only this controller's own worker, never an inherited job.
                self.process.wait(timeout=10)
        self.selector.close()
        self.process.stdin.close()
        self.process.stdout.close()
        self.log.close()
