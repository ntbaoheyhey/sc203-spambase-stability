"""Collect complete bounded-scoring receipts without inventing or repeating scores.

The supplied engine owns the original official gate and per-audio call journal.
This layer cannot override it or accept a caller-provided gate result.
"""
import copy
import fcntl
import math
from pathlib import Path
from common import artifact,read,sha,stop
from b1_frozen_test import atomic_json
from b1_score_cache import hash_value
from b1_analysis_contract import BRANCHES,index_scores


class StreamingCampaign:
    def __init__(self,directory,*,engine):
        engine.verify()
        self.engine=engine;self.rows=copy.deepcopy(engine.renderer.rows)
        self.source=artifact(__file__)
        self.binding=dict(scope=engine.renderer.scope,manifest_sha256=hash_value(self.rows),
            renderer_sha256=hash_value(engine.renderer.binding),scorer_sha256=hash_value(engine.binding),
            implementation=self.source,model_efficacy_claim=False)
        self.directory=Path(directory);self.directory.mkdir(parents=True,exist_ok=True)
        self.lock=(self.directory/'.lock').open('a')
        try:
            fcntl.flock(self.lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            atomic_json(self.directory/'binding.json',self.binding)
            self.verify()
        except BaseException:self.close();raise

    def close(self):
        if not self.lock.closed:fcntl.flock(self.lock,fcntl.LOCK_UN);self.lock.close()

    def verify(self):
        stop();self.engine.verify()
        if self.lock.closed or read(self.directory/'binding.json')!=self.binding:
            raise RuntimeError('Campaign closed or binding changed')
        if artifact(self.source['path'])!=self.source:
            raise RuntimeError('Campaign implementation changed')
        if hash_value(self.engine.renderer.rows)!=self.binding['manifest_sha256']:
            raise RuntimeError('Campaign manifest changed')

    def advance(self,maximum_samples=1,*,before_sample=None,after_sample=None):
        self.verify()
        if type(maximum_samples) is not int or maximum_samples<1:
            raise ValueError('A positive sample limit is required')
        root=self.directory/'samples';root.mkdir(exist_ok=True)
        completed=[]
        for row in self.rows:
            self.verify();sid=row['sample_id'];path=root/(hash_value(sid)+'.json')
            if path.exists():
                self._sample(row,read(path))
                continue
            # A whole batch traverses already completed records once. The
            # controller still checks gates/capacity before each new sample.
            if before_sample is not None:
                before_sample(sid)
            # Granular renderer/scorer intents govern uncertain actual calls.
            # An absent campaign-level result alone never authorizes rescoring.
            sample=self.engine.sample(sid)
            pin=artifact(self.engine.directory/'samples'/(hash_value(sid)+'.json'))
            if read(pin['path'])!=sample:raise RuntimeError('Published score sample changed')
            record=dict(sample_id=sid,source_id=row['source_id'],sample=pin,
                binding_sha256=hash_value(self.binding))
            self._sample(row,record);atomic_json(path,record);completed.append(sid)
            # The durable record precedes notification. An interrupted callback
            # cannot make this completed sample eligible for rescoring.
            if after_sample is not None:
                after_sample(sid)
            if len(completed)==maximum_samples:break
        return completed

    def _sample(self,row,record):
        sid=row['sample_id'];pin=record['sample']
        if (record['sample_id']!=sid or record['source_id']!=row['source_id'] or
            record['binding_sha256']!=hash_value(self.binding) or artifact(pin['path'])!=pin):
            raise RuntimeError('Campaign sample identity or hash changed')
        sample=read(pin['path'])
        if (sample['sample_id']!=sid or sample['source_id']!=row['source_id'] or
            sample['runtime_sha256']!=self.binding['scorer_sha256'] or
            sample['render_binding_sha256']!=self.binding['renderer_sha256'] or
            sample['scope']!=self.binding['scope']):
            raise RuntimeError('Stored score provenance changed')
        index_scores([row],sample['scores'])
        vectors=sample['embeddings']
        if len(vectors)!=10 or {r['branch'] for r in vectors}!=set(BRANCHES)|{'clean'}:
            raise RuntimeError('Complete nine branches and reference embeddings required')
        for vector in vectors:
            if (vector['sample_id']!=sid or vector['source_id']!=row['source_id'] or
                len(vector['embedding'])!=512 or any(type(v) not in (int,float) or not math.isfinite(v) for v in vector['embedding'])):
                raise RuntimeError('Invalid embedding values or identities')
        if len(sample['receipts'])!=10 or {r['branch'] for r in sample['receipts']}!=set(BRANCHES)|{'clean'}:
            raise RuntimeError('Complete execution lineage required')
        for receipt in sample['receipts']:
            if receipt['sample_id']!=sid:raise RuntimeError('Execution lineage sample changed')
            for family in ('audio','scalar','supplementary','embedding'):
                if family in receipt and artifact(receipt[family]['path'])!=receipt[family]:
                    raise RuntimeError('Execution lineage artifact changed')
        return sample

    def collect(self):
        self.verify();root=self.directory/'samples'
        paths={p.name:p for p in root.glob('*.json')}
        expected={hash_value(row['sample_id'])+'.json' for row in self.rows}
        if set(paths)!=expected:
            raise RuntimeError('Complete exact campaign coverage required before analysis')
        samples=[self._sample(row,read(paths[hash_value(row['sample_id'])+'.json'])) for row in self.rows]
        scores=[r for sample in samples for r in sample['scores']]
        index_scores(self.rows,scores)
        result=dict(scope=self.binding['scope'],manifest=self.rows,scores=scores,
            embeddings=[r for sample in samples for r in sample['embeddings']],
            receipts=[r for sample in samples for r in sample['receipts']],
            campaign_binding_sha256=hash_value(self.binding),
            samples=len(self.rows),sources=len({r['source_id'] for r in self.rows}),
            method_evidence=False,external_parity_verified=False,
            purpose='Complete input for later registered analysis; no success decision made')
        atomic_json(self.directory/'tables.json',result)
        return result
