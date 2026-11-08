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
from b1_selection_cv import evaluate_inner_cv, predict_partition, fit_routes, normalizers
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
                 protocol_sha256,include_clip,journal_factory=TrialJournal):
        # Check scope before any path is created or callback is invoked.
        validate_expectation(rows,SelectionConfig('B1-0',1.,1,1,30),input_pins,runtime,scope=scope)
        validate_partitions(rows,folds)
        if not isinstance(include_clip,bool):
            raise TypeError('Explicit canonical clipping policy required')
        from b1_score_cache import valid_hash
        if not valid_hash(protocol_sha256):
            raise ValueError('Committed protocol hash required')
        self._check_stop()
        self.rows=rows;self.folds=folds;self.pins=input_pins;self.runtime=runtime
        self.provider=provider;self.scope=scope;self.include_clip=include_clip
        self.directory=Path(directory)
        sources=['b1_selection_runner.py','b1_selection_cv.py','b1_score_cache.py',
                 'b1_selection_transform.py','b1_transfer.py','target_guard.py']
        spec=dict(rows=rows,folds=folds,input_pins=input_pins,runtime=runtime,
            protocol_sha256=protocol_sha256,include_clip=include_clip,scope=scope,
            implementation={name:digest(Path(__file__).with_name(name).read_bytes()) for name in sources})
        self.specification_hash=hash_value(spec)
        self.journal=journal_factory(self.directory/'journal',scope=scope,specification_hash=self.specification_hash)
        self.artifacts=self.directory/'artifacts';self.artifacts.mkdir(exist_ok=True)

    def close(self):self.journal.close()

    def _check_stop(self):
        if Path('STOP').exists():
            raise InterruptedError('Root STOP requested; preserve pending work')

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
            self._check_stop()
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

    def _completed_fold(self,fold):
        self.journal._audit()
        slots=[s for s in self.journal.state['slots'] if s['fold']==fold]
        if len(slots)!=MAX_PER_FOLD or any(s['status'] not in ('COMPLETE','FAIL') for s in slots):
            raise RuntimeError('Consume the committed fold budget and resolve every intent before choosing')
        return slots

    def _tie_key(self,config):
        return (config['alpha'],config['time_width']*config['frequency_width'],config['clamp_factor'],
                ('B1-0','B1-C','route').index(config['transfer']),canonical(config))

    def _read_index(self,name):
        path=self.directory/name
        if not path.exists():return None
        index=json.loads(path.read_bytes())
        if set(index)!={'specification_hash','artifact'} or index['specification_hash']!=self.specification_hash:
            raise RuntimeError('Evaluation index belongs to a different study')
        return self.read_artifact(index['artifact'])

    def _write_index(self,name,value):
        pin=self._put(value)
        payload=dict(specification_hash=self.specification_hash,artifact=pin)
        path=self.directory/name
        # Same-directory link makes the finished index visible atomically;
        # existing records are checked, never overwritten.
        raw=canonical(payload)+b'\n'
        if path.exists():
            if path.read_bytes()!=raw:raise RuntimeError('Refusing to overwrite an evaluation index')
            return
        temporary=self.directory/('.pending-'+name)
        if temporary.exists() and temporary.read_bytes()!=raw:
            raise RuntimeError('Interrupted index requires explicit recovery')
        if not temporary.exists():
            with temporary.open('xb') as stream:
                stream.write(raw);stream.flush();os.fsync(stream.fileno())
        os.link(temporary,path)
        descriptor=os.open(self.directory,os.O_RDONLY)
        try:os.fsync(descriptor)
        finally:os.close(descriptor)
        temporary.unlink()

    def _all_scores(self,config):
        self._check_stop()
        bundle=self.provider(self.rows,config,self.pins,self.runtime)
        table,binding=validate_bundle(bundle,rows=self.rows,config=config,input_pins=self.pins,
            runtime=self.runtime,scope=self.scope)
        return table,binding,self._put(bundle)

    def evaluate_outer(self,fold):
        """Choose from inner objectives, persist that choice, then expose held-out scores."""
        self._check_stop()
        if type(fold) is not int or not 0<=fold<5:raise ValueError('Invalid outer fold')
        slots=self._completed_fold(fold)
        candidates=[]
        for slot in slots:
            if slot['status']!='COMPLETE':continue
            payload=self.read_artifact(slot['result']['evidence']['evaluation'])
            summary=payload['evaluation']['summary']
            if summary['feasible'] and summary['delta_ssim']>0:
                candidates.append((slot,summary))
        winner=min(candidates,key=lambda pair:(-pair[1]['ssim'],*self._tie_key(pair[0]['config']))) if candidates else None
        config=(SelectionConfig(**winner[0]['config']) if winner else SelectionConfig('B1-0',0.,1,1,30))
        choice=dict(scope=self.scope,fold=fold,status='SELECTED_FROM_INNER_CV' if winner else 'SONICMASTER_FALLBACK',
            config=asdict(config),slot_id=winner[0]['slot_id'] if winner else None,
            inner_summary=winner[1] if winner else None,trial_slots_sha256=hash_value(slots),
            selection_uses_outer_scores=False)
        self._write_index(f'outer-{fold}-intent.json',choice)
        cached=self._read_index(f'outer-{fold}-result.json')
        if cached is not None:
            if cached['choice']!=choice:raise RuntimeError('Outer choice differs from its persisted intent')
            return cached
        table,binding,bundle_pin=self._all_scores(config)
        meta=self.folds[fold]
        fitted=[r for r in self.rows if r['source_id'] in set(meta['fitting_sources'])]
        held=[r for r in self.rows if r['source_id'] in set(meta['held_out_sources'])]
        evaluated=predict_partition(fitted,held,table,config,include_clip=self.include_clip,fold=fold)
        result=dict(scope=self.scope,choice=choice,evaluation=evaluated,binding=binding,bundle_evidence=bundle_pin,
            interpretation='Held-out performance of the selection procedure; no single fixed method claim')
        self._write_index(f'outer-{fold}-result.json',result)
        return result

    def final_comparison(self):
        """Re-evaluate the fixed sampled union on five validation folds; no new suggestions."""
        self._check_stop()
        for fold in range(5):self._completed_fold(fold)
        # Outer results are a separate procedure estimate and must be completed
        # before the full-validation fit can expose every source to selection.
        if any(self._read_index(f'outer-{f}-result.json') is None for f in range(5)):
            raise RuntimeError('Complete outer evaluations before the final validation comparison')
        slots=self.journal.state['slots']
        configs={hash_value(s['config']):s['config'] for s in slots if 'config' in s}
        union=dict(scope=self.scope,configurations=configs,trial_slots_sha256=hash_value(slots),
            new_optuna_suggestions=0,failed_trials_remain_failed=True)
        self._write_index('final-candidate-union.json',union)
        partitions=[dict(fitting_sources=f['fitting_sources'],held_out_sources=f['held_out_sources']) for f in self.folds]
        results=[]
        for config_hash,config_dict in sorted(configs.items()):
            self._check_stop()
            name='final-'+config_hash+'.json';result=self._read_index(name)
            if result is None:
                config=SelectionConfig(**config_dict)
                try:
                    table,binding,bundle_pin=self._all_scores(config)
                    evaluated=evaluate_inner_cv(self.rows,table,config,partitions,scope=self.scope,include_clip=self.include_clip)
                    result=dict(scope=self.scope,config=config_dict,config_sha256=config_hash,status='EVALUATED',
                        evaluation=evaluated,binding=binding,bundle_evidence=bundle_pin)
                except TrialUnavailable as exc:
                    result=dict(scope=self.scope,config=config_dict,config_sha256=config_hash,status='UNAVAILABLE',reason=str(exc))
                self._write_index(name,result)
            if result['config']!=config_dict or result['config_sha256']!=config_hash:
                raise RuntimeError('Final evaluation changed its sampled configuration')
            results.append(result)
        eligible=[r for r in results if r['status']=='EVALUATED' and r['evaluation']['summary']['feasible']
                  and r['evaluation']['summary']['delta_ssim']>0]
        winner=min(eligible,key=lambda r:(-r['evaluation']['summary']['ssim'],*self._tie_key(r['config']))) if eligible else None
        fitted=None
        if winner:
            bundle=self.read_artifact(winner['bundle_evidence']);config=SelectionConfig(**winner['config'])
            table,_=validate_bundle(bundle,rows=self.rows,config=config,input_pins=self.pins,runtime=self.runtime,scope=self.scope)
            fitted=(fit_routes(self.rows,table,include_clip=self.include_clip) if config.transfer=='route'
                else dict(routes={},denominators=normalizers(self.rows,table),
                          fitting_sources=sorted({r['source_id'] for r in self.rows})))
        summary=dict(scope=self.scope,status='SYNTHETIC_SELECTION' if winner else 'NO_NONTRIVIAL_SELECTION',
            sampled_unique_configurations=len(configs),evaluated=sum(r['status']=='EVALUATED' for r in results),
            unavailable=sum(r['status']=='UNAVAILABLE' for r in results),
            chosen_config=winner['config'] if winner else None,
            validation_summary=winner['evaluation']['summary'] if winner else None,
            final_fitting=fitted,counts=self.journal.counts(),new_optuna_suggestions=0,
            candidate_results_sha256=hash_value(results),frozen_selection_created=False,
            independent_generalization_estimate=False)
        self._write_index('synthetic-selection-summary.json',summary)
        return summary
