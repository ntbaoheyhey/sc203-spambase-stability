"""Committed lock and one-time evaluation contract, synthetic fixture repos only.

This module deliberately has no official-data adapter. A content hash alone
cannot establish that a metric really ran or that the original gates passed.
"""
import copy
import fcntl
import json
import math
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from b1_score_cache import hash_value, valid_hash
from b1_trial_journal import canonical, digest
from b1_selection_transform import SelectionConfig
from b1_selection_cv import validate_manifest
from target_guard import ATTRIBUTES

FIXTURE_MARKER = b'v16 synthetic-only isolated git fixture\n'


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args], stderr=subprocess.PIPE)


def committed_json(repo, relative):
    path = Path(relative)
    if path.is_absolute() or '..' in path.parts or path.as_posix() != relative or not path.parts:
        raise ValueError('Portable committed artifact path required')
    target = repo/path
    if target.is_symlink() or not target.resolve().is_relative_to(repo.resolve()):
        raise ValueError('Committed evidence must be a local regular file')
    raw = git(repo, 'show', 'HEAD:'+relative)
    if target.read_bytes() != raw or git(repo, 'diff', '--cached', '--name-only', '--', relative).strip():
        raise RuntimeError('Evidence differs from its committed HEAD bytes or staged index')
    commit = git(repo, 'log', '-1', '--format=%H', 'HEAD', '--', relative).decode().strip()
    return json.loads(raw), dict(path=relative, sha256=digest(raw), commit=commit)


def atomic_json(path, value):
    """Durable no-replacement record. Ambiguous pending writes need inspection."""
    raw = canonical(value)+b'\n'
    if path.exists():
        if path.read_bytes() != raw:
            raise RuntimeError('Immutable record already exists with different bytes')
        return
    pending = path.with_name('.pending-'+path.name)
    if pending.exists() and pending.read_bytes() != raw:
        raise RuntimeError('Interrupted record differs; no silent replacement')
    if not pending.exists():
        with pending.open('xb') as stream:
            stream.write(raw); stream.flush(); os.fsync(stream.fileno())
    os.link(pending, path)
    fd = os.open(path.parent, os.O_RDONLY)
    try: os.fsync(fd)
    finally: os.close(fd)
    pending.unlink()


class FrozenTest:
    def __init__(self, repo, *, freeze_path, manifest_path, runtime, scope):
        if scope != 'synthetic':
            raise RuntimeError('Official-data freeze/test execution is not connected')
        self.repo = Path(repo).resolve()
        if not (self.repo/'.git/SC203_SYNTHETIC_FIXTURE').is_file():
            raise RuntimeError('An isolated synthetic repository is required')
        if (self.repo/'.git/SC203_SYNTHETIC_FIXTURE').read_bytes() != FIXTURE_MARKER or git(self.repo, 'remote').strip():
            raise RuntimeError('Synthetic fixture must have the exact marker and no remote')
        self.freeze_path = freeze_path; self.manifest_path = manifest_path
        self.runtime = copy.deepcopy(runtime)
        self._check_stop()
        freeze, fp = committed_json(self.repo, freeze_path)
        rows, mp = committed_json(self.repo, manifest_path)
        validate_manifest(rows, 'synthetic')
        expected = {'schema','scope','status','config','routes','denominators','selection_sources',
                    'selection_result','test_manifest_sha256','runtime_sha256','utc'}
        if set(freeze) != expected or freeze['schema'] != 1 or freeze['scope'] != 'synthetic' or freeze['status'] != 'SYNTHETIC_FREEZE':
            raise ValueError('Explicit synthetic frozen-selection schema required')
        SelectionConfig(**freeze['config']).validate()
        if freeze['test_manifest_sha256'] != hash_value(rows) or freeze['runtime_sha256'] != hash_value(runtime):
            raise ValueError('Frozen test manifest or runtime differs')
        sources = freeze['selection_sources']
        if not isinstance(sources,list) or not sources or len(set(sources)) != len(sources) or any(not isinstance(s,str) or not s for s in sources):
            raise ValueError('Unique selection source identities required')
        if set(sources) & {r['source_id'] for r in rows}:
            raise ValueError('Selection/test sources overlap')
        if not set(freeze['routes']) <= set(ATTRIBUTES) or any(v not in ('S','B1-0','B1-C') for v in freeze['routes'].values()):
            raise ValueError('Invalid frozen routes')
        if not set(freeze['denominators']) <= set(ATTRIBUTES) or any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<0 for v in freeze['denominators'].values()):
            raise ValueError('Invalid frozen normalizers')
        selection_pin = freeze['selection_result']
        if set(selection_pin) != {'path','sha256'} or not valid_hash(selection_pin['sha256']):
            raise ValueError('Committed selection result reference required')
        summary, sp = committed_json(self.repo, selection_pin['path'])
        if sp['sha256'] != selection_pin['sha256']:
            raise ValueError('Selection result hash differs')
        if (summary['scope'] != 'synthetic' or summary['status'] != 'SYNTHETIC_SELECTION'
            or summary['chosen_config'] != freeze['config'] or not summary['validation_summary']['feasible']
            or summary['validation_summary']['delta_ssim'] <= 0
            or summary['final_fitting']['routes'] != freeze['routes']
            or summary['final_fitting']['denominators'] != freeze['denominators']
            or summary['final_fitting']['fitting_sources'] != sources):
            raise ValueError('Freeze does not match the committed selection outcome')
        self.freeze = copy.deepcopy(freeze); self.rows = copy.deepcopy(rows)
        self.pins = dict(freeze=fp,manifest=mp,selection=sp)
        self.spec = dict(scope=scope,pins=self.pins,runtime_sha256=hash_value(runtime),
                         implementation_sha256=digest(Path(__file__).read_bytes()))
        self.binding = hash_value(self.spec)
        # One fixed registry per repository, independent of freeze/config hash.
        # Changing configuration or selecting a new directory cannot reset it.
        self.directory = self.repo/'.v16-synthetic-test-once'
        self.directory.mkdir(exist_ok=True)
        self.lock = (self.directory/'.lock').open('a')
        try:
            fcntl.flock(self.lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            self.path = self.directory/'events.jsonl'
            self._poisoned = False
            self.events = [json.loads(line) for line in self.path.read_text().splitlines()] if self.path.exists() else []
            self._audit()
            if not self.events:self._append('INITIALIZED',dict(spec=self.spec))
            if self.events[0]['payload']['spec'] != self.spec:
                raise RuntimeError('Test cohort already bound to a different freeze/runtime/implementation')
        except BaseException:
            self.close();raise

    def close(self):
        if hasattr(self,'lock') and not self.lock.closed:
            fcntl.flock(self.lock,fcntl.LOCK_UN);self.lock.close()

    def _check_stop(self):
        if Path('STOP').exists() or (self.repo/'STOP').exists():
            raise InterruptedError('STOP requested; no new evaluation')

    def _verify_committed(self):
        self._check_stop()
        for pin in self.pins.values():
            _, current = committed_json(self.repo,pin['path'])
            if current != pin:raise RuntimeError('Committed evidence changed after the test lock')

    def _audit(self):
        previous = None; self.states = {}
        ids = {r['sample_id'] for r in self.rows}
        for index,event in enumerate(self.events):
            core = {k:v for k,v in event.items() if k!='event_hash'}
            if event['revision'] != index or event['previous'] != previous or hash_value(core) != event['event_hash']:
                raise RuntimeError('Test journal integrity failure')
            previous = event['event_hash'];kind = event['kind'];payload=event['payload']
            if kind == 'INITIALIZED':
                if index != 0:raise RuntimeError('Repeated initialization')
            elif kind == 'INTENT':
                sid=payload['sample_id']
                if index==0 or sid not in ids or sid in self.states or any(s=='INTENT' for s in self.states.values()):
                    raise RuntimeError('Duplicate, unknown or overlapping evaluation intent')
                self.states[sid]='INTENT'
            elif kind == 'COMPLETE':
                sid=payload['sample_id']
                if self.states.get(sid)!='INTENT':raise RuntimeError('Completion without its unique intent')
                self.states[sid]='COMPLETE'
            else:raise RuntimeError('Unknown journal transition')
        if self.path.exists() and not self.events:raise RuntimeError('Empty existing journal is ambiguous')

    def _append(self, kind, payload):
        if self.lock.closed or self._poisoned:raise RuntimeError('Closed or uncertain journal')
        core=dict(revision=len(self.events),previous=self.events[-1]['event_hash'] if self.events else None,
                  utc=datetime.now(timezone.utc).isoformat(),kind=kind,payload=payload)
        event=dict(core,event_hash=hash_value(core))
        try:
            with self.path.open('ab') as stream:
                stream.write(canonical(event)+b'\n');stream.flush();os.fsync(stream.fileno())
            self.events.append(event);self._audit()
        except BaseException:
            self._poisoned=True;raise

    def _result_path(self,sid):return self.directory/(hash_value(sid)+'.json')

    def _read_result(self,sid):
        value=json.loads(self._result_path(sid).read_bytes())
        row=next(r for r in self.rows if r['sample_id']==sid)
        if set(value) != {'binding','sample_sha256','scores'} or value['binding']!=self.binding or value['sample_sha256']!=hash_value(row):
            raise RuntimeError('Saved result does not match this frozen execution')
        if not value['scores'] or any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in value['scores'].values()):
            raise ValueError('Finite synthetic scalar scores required')
        completed=[e for e in self.events if e['kind']=='COMPLETE' and e['payload']['sample_id']==sid]
        if completed and completed[0]['payload']['result_sha256']!=digest(self._result_path(sid).read_bytes()):
            raise RuntimeError('Saved completed score changed')
        return value

    def evaluate(self, provider):
        self._verify_committed();self._audit()
        results=[]
        for row in self.rows:
            self._verify_committed();sid=row['sample_id'];state=self.states.get(sid)
            if state is not None:
                if not self._result_path(sid).exists():
                    raise RuntimeError('Prior intent has no durable result; do not invoke the scorer again')
                value=self._read_result(sid)
                if state=='INTENT':self._append('COMPLETE',dict(sample_id=sid,result_sha256=digest(self._result_path(sid).read_bytes())))
                results.append(value);continue
            self._append('INTENT',dict(sample_id=sid,binding=self.binding))
            try:
                scores=provider(copy.deepcopy(row),copy.deepcopy(self.freeze))
                value=dict(binding=self.binding,sample_sha256=hash_value(row),scores=scores)
                self._verify_committed()
                if not isinstance(scores,dict) or not scores or any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in scores.values()):
                    raise ValueError('Invalid synthetic result')
                atomic_json(self._result_path(sid),value)
                self._append('COMPLETE',dict(sample_id=sid,result_sha256=digest(self._result_path(sid).read_bytes())))
            except BaseException:
                self._poisoned=True;raise
            results.append(value)
        return dict(scope='synthetic',binding=self.binding,results=results,samples=len(results),
                    actual_test_scores=0,external_execution_verified=False)
