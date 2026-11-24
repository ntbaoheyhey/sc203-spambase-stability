# Selected-analysis adapter; fixed campaign sources remain immutable.
"""Durable aggregate-group results bound to exact tables and analysis sources."""
import fcntl
import copy
from pathlib import Path

from common import artifact, read, stop
from b1_collected_evidence import digest
from b1_official_controller import atomic_document


class GroupCache:
    def __init__(self, directory, *, binding):
        stop()
        scope=binding.get('scope')
        if scope=='official_test':
            from b1_authorized_protocol import require_execution_gates
            require_execution_gates()
        elif scope!='synthetic':
            raise ValueError('Explicit aggregate cache scope required')
        if set(binding)!={'scope','tables','sources','runtime','parameters'}:
            raise ValueError('Exact table, source and statistical-runtime binding required')
        self.binding=copy.deepcopy(binding)
        self.scope=scope
        self.verify_inputs()
        self.directory=Path(directory)
        if self.directory.is_symlink() or not self.directory.resolve().is_relative_to(Path.cwd().resolve()):
            raise ValueError('Aggregate cache must remain within the worktree')
        self.directory.mkdir(parents=True,exist_ok=True)
        self.lock=(self.directory/'.lock').open('a')
        self.reused=0;self.computed=0
        try:
            fcntl.flock(self.lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            atomic_document(self.directory/'binding.json',binding)
        except BaseException:
            self.close();raise

    def verify_inputs(self):
        stop()
        for pin in [self.binding['tables'],self.binding['runtime'],*self.binding['sources']]:
            if artifact(pin['path'])!=pin:
                raise RuntimeError('Aggregate input/source identity changed')

    def close(self):
        if not self.lock.closed:
            fcntl.flock(self.lock,fcntl.LOCK_UN);self.lock.close()

    def verify_analysis(self, manifest, scores, embeddings, *, include_clip, frozen_denominators):
        """Bind the actual in-memory payload, including guard configuration."""
        self.verify_inputs()
        tables=read(self.binding['tables']['path'])
        if (tables['manifest']!=manifest or tables['scores']!=scores or
                tables['embeddings']!=embeddings or tables['scope']!=self.scope):
            raise ValueError('Analysis payload differs from pinned tables')
        expected=dict(include_clip=include_clip, frozen_denominators=frozen_denominators, seed=20261108, source_resamples=1000)
        if self.binding['parameters']!=expected:
            raise ValueError('Aggregate analysis parameters differ')

    def get_or_compute(self, sample_ids, calculate):
        if self.lock.closed:raise RuntimeError('Aggregate cache is closed')
        self.verify_inputs()
        if read(self.directory/'binding.json')!=self.binding:
            raise RuntimeError('Aggregate cache binding changed')
        if not sample_ids or len(sample_ids)!=len(set(sample_ids)):
            raise ValueError('Unique nonempty group membership required')
        if self.scope=='synthetic' and any(not sid.startswith('synthetic-') for sid in sample_ids):
            raise ValueError('Generated group identities required')
        request=dict(binding_sha256=digest(self.binding),sample_ids=list(sample_ids))
        folder=self.directory/digest(request);folder.mkdir(exist_ok=True)
        path=folder/'result.json'
        if path.exists():
            seal=folder/'complete.json'
            if seal.exists() and read(seal)!=dict(result=artifact(path)):
                raise RuntimeError('Aggregate completion seal differs')
            saved=read(path)
            if saved['request']!=request or saved['value_sha256']!=digest(saved['value']):
                raise RuntimeError('Aggregate result request/content differs')
            atomic_document(seal,dict(result=artifact(path)))
            self.reused+=1
            return saved['value']
        if (folder/'complete.json').exists():
            raise RuntimeError('Aggregate result missing behind completion seal')
        # Deterministic analysis is safely replayable from unchanged scored
        # tables. This never authorizes replaying a model/evaluator invocation.
        atomic_document(folder/'intent.json',request)
        value=calculate()
        self.verify_inputs()
        atomic_document(path,dict(request=request,value=value,value_sha256=digest(value)))
        atomic_document(folder/'complete.json',dict(result=artifact(path)))
        self.computed+=1
        return value
