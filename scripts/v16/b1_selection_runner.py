"""Bounded nested-CV orchestration over provenance-bound synthetic score caches.

No real metric provider is connected. No freeze or test scoring is exposed.
Unexpected cache/runtime errors leave the current intent pending for inspection.
"""
import json
import os
from dataclasses import asdict
from pathlib import Path
from b1_trial_journal import TrialJournal, canonical, digest, MAX_PER_FOLD
from b1_score_cache import validate_bundle, validate_expectation, hash_value
from b1_selection_cv import evaluate_inner_cv
from b1_selection_transform import SelectionConfig


class TrialUnavailable(Exception):
    """Explicit, diagnosed unavailable evaluation; consumes its existing slot."""


def validate_partitions(rows, folds):
    sources={r['source_id'] for r in rows};seen=set()
    if len(folds)!=5:
        raise ValueError('Five source-disjoint outer folds required')
    for index,fold in enumerate(folds):
        fit,held=map(set,(fold['fitting_sources'],fold['held_out_sources']))
        if fold['outer_fold']!=index or not fit or not held or fit&held or fit|held!=sources or seen&held:
            raise ValueError('Outer folds must be a complete disjoint source partition')
        seen|=held;inner_seen=set()
        if len(fold['inner_partitions'])!=4:
            raise ValueError('Four inner folds required')
        for part in fold['inner_partitions']:
            train,valid=map(set,(part['fitting_sources'],part['held_out_sources']))
            if not train or not valid or train&valid or train|valid!=fit or inner_seen&valid:
                raise ValueError('Inner folds must partition only the outer fitting sources')
            inner_seen|=valid
        if inner_seen!=fit:
            raise ValueError('Incomplete inner partition')
    if seen!=sources:
        raise ValueError('Incomplete outer partition')


def constraint_vector(summary):
    guard=summary['guard']
    if guard['status']=='UNRESOLVED':
        raise TrialUnavailable('UNRESOLVED_FITTING_NORMALIZER')
    eligible=[r['normalized_deterioration'] for r in guard['attributes']
              if r['included'] and r['n'] and r['eligible']]
    return [summary['constraints']['pq'],summary['constraints']['kl'],
            guard['average_normalized_deterioration']-.02,max(eligible,default=0.)-.05]


class SelectionRunner:
    def __init__(self,directory,*,rows,folds,input_pins,runtime,provider,scope,
                 protocol_sha256,include_clip):
        # Check scope before any path is created or callback is invoked.
        validate_expectation(rows,SelectionConfig('B1-0',1.,1,1,30),input_pins,runtime,scope=scope)
        validate_partitions(rows,folds)
        if not isinstance(include_clip,bool):
            raise TypeError('Explicit canonical clipping policy required')
        from b1_score_cache import valid_hash
        if not valid_hash(protocol_sha256):
            raise ValueError('Committed protocol hash required')
        self.rows=rows;self.folds=folds;self.pins=input_pins;self.runtime=runtime
        self.provider=provider;self.scope=scope;self.include_clip=include_clip
        self.directory=Path(directory)
        sources=['b1_selection_runner.py','b1_selection_cv.py','b1_score_cache.py',
                 'b1_selection_transform.py','b1_transfer.py','target_guard.py']
        spec=dict(rows=rows,folds=folds,input_pins=input_pins,runtime=runtime,
            protocol_sha256=protocol_sha256,include_clip=include_clip,scope=scope,
            implementation={name:digest(Path(__file__).with_name(name).read_bytes()) for name in sources})
        self.specification_hash=hash_value(spec)
        self.journal=TrialJournal(self.directory/'journal',scope=scope,specification_hash=self.specification_hash)
        self.artifacts=self.directory/'artifacts';self.artifacts.mkdir(exist_ok=True)

    def close(self):self.journal.close()

    def _put(self,value):
        raw=canonical(value)+b'\n';pin=digest(raw);name=pin+'.json';path=self.artifacts/name
        if path.exists():
            if path.read_bytes()!=raw:
                raise RuntimeError('Content-addressed artifact mismatch')
        else:
            with path.open('xb') as stream:
                stream.write(raw);stream.flush();os.fsync(stream.fileno())
            descriptor=os.open(self.artifacts,os.O_RDONLY)
            try:os.fsync(descriptor)
            finally:os.close(descriptor)
        return dict(name=name,sha256=pin)

    def read_artifact(self,pin):
        if pin['name']!=pin['sha256']+'.json' or Path(pin['name']).name!=pin['name']:
            raise ValueError('Invalid local artifact reference')
        raw=(self.artifacts/pin['name']).read_bytes()
        if digest(raw)!=pin['sha256']:
            raise RuntimeError('Evaluation evidence hash mismatch')
        return json.loads(raw)

    def advance_fold(self,fold,*,maximum_new_allocations=30):
        if type(fold) is not int or not 0<=fold<5 or type(maximum_new_allocations) is not int or maximum_new_allocations<0:
            raise ValueError('Valid fold and nonnegative bounded allocation count required')
        meta=self.folds[fold]
        rows=[r for r in self.rows if r['source_id'] in set(meta['fitting_sources'])]
        pins={r['sample_id']:self.pins[r['sample_id']] for r in rows}
        initial=sum(s['fold']==fold for s in self.journal.state['slots'])
        while True:
            slots=[s for s in self.journal.state['slots'] if s['fold']==fold]
            pending=self.journal._pending(fold)
            if pending is None and (len(slots)>=MAX_PER_FOLD or len(slots)-initial>=maximum_new_allocations):
                break
            slot=self.journal.sample(fold)
            if slot['status']=='RESULT_READY':
                self.read_artifact(slot['result']['evidence']['evaluation'])
                self.journal.finalize(fold)
                continue
            config=SelectionConfig(**slot['config'])
            try:
                bundle=self.provider(rows,config,pins,self.runtime)
                table,binding=validate_bundle(bundle,rows=rows,config=config,input_pins=pins,
                    runtime=self.runtime,scope=self.scope)
                evaluated=evaluate_inner_cv(rows,table,config,meta['inner_partitions'],
                    scope=self.scope,include_clip=self.include_clip)
                pin=self._put(dict(scope=self.scope,specification_hash=self.specification_hash,
                    fold=fold,slot_id=slot['slot_id'],config=asdict(config),binding=binding,
                    bundle_evidence=self._put(bundle),evaluation=evaluated))
                violations=constraint_vector(evaluated['summary'])
            except TrialUnavailable as exc:
                # No replacement allocation; retain the original config and an
                # explicit diagnosis. Unexpected failures are NOT swallowed.
                failure=self._put(dict(scope=self.scope,slot_id=slot['slot_id'],
                    config=slot['config'],failure_type=type(exc).__name__,reason=str(exc)))
                self.journal.fail(fold,reason='Diagnosed unavailable evaluation; evidence '+failure['sha256'])
                continue
            self.journal.store_result(fold,config_sha256=slot['config_sha256'],
                objective=evaluated['summary']['ssim'],constraint_values=violations,
                evidence=dict(evaluation=pin,source_fold_sha256=hash_value(meta),
                              config_sha256=slot['config_sha256']))
            self.journal.finalize(fold)
        return self.journal.counts()
