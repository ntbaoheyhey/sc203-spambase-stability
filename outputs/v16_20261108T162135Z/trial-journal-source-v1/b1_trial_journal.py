"""Prospective durable trial accounting, exercised only by synthetic fixtures.

No real-audio scoring adapter is exposed here. A future production wrapper must
verify gates, official-val provenance, cache recipes and source-fold membership.
Snapshots are locally generated trusted pickle files, hash-verified before load.
"""
import fcntl
import copy
import hashlib
import json
import math
import os
import pickle
import platform
from pathlib import Path
import optuna
import numpy as np
from b1_selection_transform import SelectionConfig

SEEDS = tuple(range(20261108, 20261113))
MAX_PER_FOLD = 30
MAX_TOTAL = 150


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def constraints(trial):
    return trial.user_attrs['constraint_values']


class TrialJournal:
    def __init__(self, directory, *, scope, specification_hash):
        if scope != 'synthetic':
            raise RuntimeError('Real selection is not connected: original gates and provenance remain required')
        if optuna.__version__ != '4.5.0':
            raise RuntimeError('Pinned Optuna4.5.0 required')
        if len(specification_hash) != 64 or any(c not in '0123456789abcdef' for c in specification_hash):
            raise ValueError('SHA256 specification pin required')
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.lock = (self.directory/'.lock').open('a')
        try:
            fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BaseException:
            self.lock.close()
            raise
        self.path = self.directory/'events.jsonl'
        self.spec = dict(scope=scope, specification_hash=specification_hash,
                         implementation_hash=digest(Path(__file__).read_bytes()),
                         optuna=optuna.__version__, numpy=np.__version__, python=platform.python_version(),
                         seeds=list(SEEDS), maximum_total=MAX_TOTAL, maximum_per_fold=MAX_PER_FOLD,
                         sampler='TPE', startup_trials=10, parallel_workers=1, pruning=False)
        try:
            if self.path.exists():
                self.events = [json.loads(line) for line in self.path.read_text().splitlines()]
                if not self.events:
                    raise RuntimeError('Empty pre-existing journal needs explicit recovery')
                previous = None
                for revision, event in enumerate(self.events):
                    core = {k:v for k,v in event.items() if k != 'event_hash'}
                    if event['revision'] != revision or event['previous_event_hash'] != previous or digest(canonical(core)) != event['event_hash']:
                        raise RuntimeError('Journal chain integrity failure')
                    previous = event['event_hash']
                latest = self.events[-1]
                if latest['spec'] != self.spec:
                    raise RuntimeError('Runtime, source or specification changed; no silent resume')
                name = latest['snapshot']
                if Path(name).name != name:
                    raise RuntimeError('Snapshot path must remain inside the private journal')
                raw = (self.directory/name).read_bytes()
                if digest(raw) != latest['snapshot_sha256']:
                    raise RuntimeError('Snapshot integrity failure; do not deserialize')
                self.state = pickle.loads(raw)
            else:
                self.events = []
                self.state = dict(studies=[optuna.create_study(direction='maximize',
                    study_name=f'v16-synthetic-outer-{fold}',
                    sampler=optuna.samplers.TPESampler(seed=seed, n_startup_trials=10,
                                                       constraints_func=constraints),
                    pruner=optuna.pruners.NopPruner()) for fold,seed in enumerate(SEEDS)], slots=[])
                self._save('INITIALIZED', {})
            self._audit()
        except BaseException:
            self.close()
            raise

    def close(self):
        if not self.lock.closed:
            fcntl.flock(self.lock, fcntl.LOCK_UN)
            self.lock.close()

    def _audit(self):
        slots = self.state['slots']
        if len(slots)>MAX_TOTAL or any(sum(s['fold']==f for s in slots)>MAX_PER_FOLD for f in range(5)):
            raise RuntimeError('Trial allocation exceeds the committed budget')
        for fold, study in enumerate(self.state['studies']):
            linked = [s for s in slots if s['fold']==fold and 'trial_number' in s]
            if len(study.trials) != len(linked):
                raise RuntimeError('Unaccounted study trial; no replacement or blind retry')
            for slot in linked:
                trial = study.trials[slot['trial_number']]
                if trial.params != slot['config']:
                    raise RuntimeError('Trial identity changed after reservation')

    def _save(self, kind, details):
        if self.lock.closed:
            raise RuntimeError('Closed journal cannot be modified')
        self._audit()
        raw = pickle.dumps(self.state, protocol=pickle.HIGHEST_PROTOCOL)
        hashed = digest(raw)
        name = 'state-'+hashed+'.pickle'
        target = self.directory/name
        if target.exists():
            if digest(target.read_bytes()) != hashed:
                raise RuntimeError('Existing snapshot hash mismatch')
        else:
            with target.open('xb') as stream:
                stream.write(raw); stream.flush(); os.fsync(stream.fileno())
        core = dict(revision=len(self.events), kind=kind, details=details, spec=self.spec,
            previous_event_hash=self.events[-1]['event_hash'] if self.events else None,
            snapshot=name, snapshot_sha256=hashed)
        event = dict(core, event_hash=digest(canonical(core)))
        with self.path.open('ab') as stream:
            stream.write(canonical(event)+b'\n'); stream.flush(); os.fsync(stream.fileno())
        self.events.append(event)

    def _pending(self, fold):
        pending = [s for s in self.state['slots'] if s['fold']==fold and s['status'] in ('RESERVED','INTENT','RESULT_READY')]
        if len(pending)>1:
            raise RuntimeError('Multiple unfinished slots in one serial study')
        return pending[0] if pending else None

    def reserve(self, fold):
        if type(fold) is not int or not 0 <= fold < 5:
            raise ValueError('One of five source folds required')
        slot = self._pending(fold)
        if slot is not None:
            return copy.deepcopy(slot)
        slots = self.state['slots']
        if len(slots)>=MAX_TOTAL or sum(s['fold']==fold for s in slots)>=MAX_PER_FOLD:
            raise RuntimeError('TRIAL_BUDGET_EXHAUSTED')
        slot = dict(slot_id=len(slots), fold=fold, status='RESERVED')
        slots.append(slot)
        # Count the slot before asking Optuna or calling any score provider.
        self._save('SLOT_RESERVED', dict(slot))
        return copy.deepcopy(slot)

    def sample(self, fold):
        self.reserve(fold)
        slot = self._pending(fold)
        if slot['status'] == 'RESERVED':
            trial = self.state['studies'][fold].ask()
            config = dict(transfer=trial.suggest_categorical('transfer',['B1-0','B1-C','route']),
                alpha=trial.suggest_float('alpha',0.,1.),
                time_width=trial.suggest_categorical('time_width',[1,3,5,9]),
                frequency_width=trial.suggest_categorical('frequency_width',[1,3,5,9]),
                clamp_factor=trial.suggest_categorical('clamp_factor',[5,10,20,30]))
            SelectionConfig(**config).validate()
            slot.update(trial_number=trial.number, config=config,
                        config_sha256=digest(canonical(config)), status='INTENT')
            self._save('TRIAL_INTENT', dict(slot))
        return copy.deepcopy(slot)

    def store_result(self, fold, *, config_sha256, objective, constraint_values, evidence):
        slot = self._pending(fold)
        if slot is None or slot['status']!='INTENT' or slot['config_sha256']!=config_sha256:
            raise RuntimeError('Result must match an unfinished immutable trial intent')
        if isinstance(objective,bool) or not isinstance(objective,(int,float)) or not math.isfinite(objective):
            raise ValueError('Finite objective required; missing scores cannot become favorable constants')
        if len(constraint_values)!=4 or any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in constraint_values):
            raise ValueError('Finite PQ, KL, mean-guard and eligible-guard violations required')
        canonical(evidence)  # no NaN or unserializable evidence accepted
        slot.update(result=dict(objective=objective,constraints=list(constraint_values),evidence=copy.deepcopy(evidence)),
                    status='RESULT_READY')
        self._save('RESULT_STORED', dict(slot))

    def finalize(self, fold):
        slot = self._pending(fold)
        if slot is None or slot['status']!='RESULT_READY':
            raise RuntimeError('A stored result is required before completing a trial')
        study = self.state['studies'][fold]
        frozen = study.trials[slot['trial_number']]
        trial = optuna.trial.Trial(study, frozen._trial_id)
        trial.set_user_attr('constraint_values', slot['result']['constraints'])
        trial.set_user_attr('result_sha256', digest(canonical(slot['result'])))
        study.tell(trial, slot['result']['objective'])
        slot['status']='COMPLETE'
        self._save('TRIAL_COMPLETED', dict(slot))
        return copy.deepcopy(slot)

    def fail(self, fold, *, reason):
        slot = self._pending(fold)
        if slot is None or slot['status']=='RESULT_READY':
            raise RuntimeError('Cannot replace a stored result or fail an absent slot')
        if 'trial_number' in slot:
            self.state['studies'][fold].tell(slot['trial_number'],state=optuna.trial.TrialState.FAIL)
        slot.update(status='FAIL',failure_reason=str(reason))
        self._save('TRIAL_FAILED_COUNTED', dict(slot))

    def counts(self):
        return dict(allocated=len(self.state['slots']),
            per_fold=[sum(s['fold']==f for s in self.state['slots']) for f in range(5)],
            complete=sum(s['status']=='COMPLETE' for s in self.state['slots']),
            failed=sum(s['status']=='FAIL' for s in self.state['slots']),
            pending=sum(s['status'] in ('RESERVED','INTENT','RESULT_READY') for s in self.state['slots']),
            real_trials=0,scope='synthetic')
