"""Invented metadata only: preserve the budget and forbid three exact calls."""
import copy
from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from test_b1_final_availability import Base, Config, fixture
from b1_final_availability import digest
from b1_val_runner import SelectionRunner
from final_availability import three_request_runner


def third_fixture():
    sample = Base()
    config = Config(transfer='route', alpha=.2)
    return dict(slot_id=37, sample_id='invented', branch='B1-0',
        config=asdict(config), intent=dict(sha256='3'*64),
        specification=dict(inputs={b:sample.pins['invented'][b] for b in ('X','V','S')},
            branch='B1-0', config=asdict(replace(config, transfer='B1-0')),
            runtime=digest(sample.runtime)),
        request=dict(clean=sample.pins['invented']['C'], attributes=['bright']))


class V18AvailabilityTests(unittest.TestCase):
    def runner(self, base=Base):
        return three_request_runner(base, fixture(), third_fixture(), lambda:None)()

    def test_three_exact_requests_refused_without_changing_trial_state(self):
        r = self.runner()
        r.configs = [Config(), Config(alpha=.9), Config(transfer='route', alpha=.2), Config(alpha=.1)]
        before = r.journal
        result = r.final_comparison()
        self.assertEqual([v['status'] for v in result], ['UNAVAILABLE']*3+['FAKE_CALLBACK'])
        self.assertEqual(r.calls, [Config(alpha=.1)])
        self.assertEqual(r.journal, before)

    def test_inner_and_outer_behavior_unchanged(self):
        r = self.runner()
        self.assertEqual(r._all_scores(Config(alpha=.2))['status'], 'FAKE_CALLBACK')

    def test_new_recipe_is_not_excluded(self):
        r = self.runner()
        r.configs = [Config(alpha=.2, time_width=1)]
        self.assertEqual(r.final_comparison()[0]['status'], 'FAKE_CALLBACK')

    def test_changed_third_identity_is_failure(self):
        for change in ('X','V','S','C','attributes','runtime'):
            r = self.runner()
            r.configs = [Config(alpha=.2)]
            if change == 'attributes': r.rows[0]['attributes'] = ['dark']
            elif change == 'runtime': r.runtime['changed'] = True
            else: r.pins['invented'][change] = 'changed'
            with self.assertRaises(RuntimeError): r.final_comparison()
            self.assertEqual(r.calls, [])

    def test_missing_source_refuses(self):
        r = self.runner(); r.configs = [Config(alpha=.2)]; r.rows = []
        with self.assertRaises(RuntimeError): r.final_comparison()

    def test_wrong_slot_refuses(self):
        third = third_fixture(); third['slot_id'] = 38
        with self.assertRaises(ValueError):
            three_request_runner(Base, fixture(), third, lambda:None)

    def test_unexpected_failure_propagates(self):
        class Broken(Base):
            def _all_scores(self, config): raise RuntimeError('unexpected')
        r = self.runner(Broken); r.configs = [Config(alpha=.1)]
        with self.assertRaisesRegex(RuntimeError, 'unexpected'): r.final_comparison()
        self.assertFalse(r._checking_final_availability)

    def test_original_final_union_150_resolves_147_plus_3_and_reopens(self):
        class OriginalFinal(SelectionRunner, Base):
            def __init__(self):
                Base.__init__(self)
                configs = [Config(alpha=(i+1)/1000) for i in range(150)]
                configs[0] = Config(); configs[4] = Config(alpha=.9)
                configs[37] = Config(transfer='route', alpha=.2)
                slots = [dict(slot_id=i, fold=i//30, status='FAIL' if i in (0,4) else 'COMPLETE',
                              config=asdict(config)) for i,config in enumerate(configs)]
                self.journal = SimpleNamespace(state=dict(slots=slots), _audit=lambda:None,
                    counts=lambda:dict(allocated=150, complete=148, failed=2, pending=0, per_fold=[30]*5))
                self.indexes = {f'outer-{f}-result.json':dict(generated=True) for f in range(5)}
                self.scope = 'official_val'; self.include_clip = True
                self.folds = [dict(fitting_sources=['invented'],held_out_sources=['held']) for _ in range(5)]
            def _read_index(self, name): return self.indexes.get(name)
            def _write_index(self, name, value):
                if name in self.indexes: assert self.indexes[name] == value
                self.indexes[name] = copy.deepcopy(value)
            def _all_scores(self, config):
                self.calls.append(config)
                return {}, {}, {}
        r = self.runner(OriginalFinal); before = copy.deepcopy(r.journal.state)
        with patch('b1_val_runner.evaluate_inner_cv', return_value=dict(summary=dict(feasible=False))):
            result = r.final_comparison()
            self.assertEqual(result['sampled_unique_configurations'], 150)
            self.assertEqual(result['evaluated'], 147)
            self.assertEqual(result['unavailable'], 3)
            self.assertEqual(result['new_optuna_suggestions'], 0)
            self.assertEqual(r.journal.state, before)
            self.assertEqual(len(r.calls), 147)
            self.assertEqual(r.final_comparison(), result)
            self.assertEqual(len(r.calls), 147)


if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(V18AvailabilityTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    sources = ['scripts/v18/final_availability.py','scripts/v18/resume_validation.py',
               'scripts/v18/test_final_availability.py','scripts/v16/b1_final_availability.py',
               'scripts/v16/b1_val_runner.py']
    receipt = dict(status='PASS' if result.wasSuccessful() else 'FAIL', tests=result.testsRun,
                   failures=len(result.failures), errors=len(result.errors),
                   sources=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest()) for p in sources],
                   scope='Generated metadata, fake provider; no real scores', new_trials=0,
                   new_metric_calls=0, new_gpu_hours=0)
    if len(sys.argv) == 2:
        with Path(sys.argv[1]).open('x') as stream:
            json.dump(receipt, stream, indent=2); stream.write('\n')
    print(json.dumps(receipt))
    raise SystemExit(0 if result.wasSuccessful() else 1)
