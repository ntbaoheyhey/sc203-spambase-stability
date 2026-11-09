"""Generated metadata only; exercise final-stage loss handling, never scores."""
import copy
from dataclasses import dataclass, asdict, replace
import unittest

from b1_final_availability import availability_runner, digest
from b1_val_runner import TrialUnavailable


@dataclass(frozen=True)
class Config:
    transfer: str = 'B1-0'
    alpha: float = .5
    time_width: int = 9
    frequency_width: int = 3
    clamp_factor: int = 20


class Base:
    def __init__(self):
        self.rows = [dict(sample_id='invented', attributes=['bright'])]
        self.pins = dict(invented={b:b*64 for b in ('X','V','S','C')})
        self.runtime = dict(invented_runtime=True)
        self.calls = []
        self.configs = [Config(), Config(alpha=.9), Config(alpha=.2)]
        self.journal = b'original failed slots remain charged\n'

    def _all_scores(self, config):
        self.calls.append(config)
        return dict(status='FAKE_CALLBACK', config=asdict(config))

    def final_comparison(self):
        output = []
        for config in self.configs:
            try: output.append(self._all_scores(config))
            except TrialUnavailable as exc:
                output.append(dict(status='UNAVAILABLE', reason=str(exc)))
        return output


def fixture():
    sample = Base()
    diagnoses = []
    for slot, config, branch in ((0,Config(),'B1-C'),(4,Config(alpha=.9),'B1-0')):
        diagnoses.append(dict(slot_id=slot, sample_id='invented', branch=branch,
            config=asdict(config), intent=dict(sha256=str(slot)*64),
            specification=dict(inputs={b:sample.pins['invented'][b] for b in ('X','V','S')},
                branch=branch, config=asdict(replace(config,transfer=branch)),
                runtime=digest(sample.runtime)),
            request=dict(clean=sample.pins['invented']['C'], attributes=['bright'])))
    return diagnoses


class AvailabilityTests(unittest.TestCase):
    def runner(self, base=Base, verify=lambda:None):
        return availability_runner(base, fixture(), verify)()

    def test_known_calls_never_reached_and_union_retained(self):
        runner = self.runner(); before = runner.journal
        result = runner.final_comparison()
        self.assertEqual([r['status'] for r in result],['UNAVAILABLE','UNAVAILABLE','FAKE_CALLBACK'])
        self.assertEqual(runner.calls,[Config(alpha=.2)])
        self.assertEqual(runner.journal,before)

    def test_outer_or_trial_calls_unmodified(self):
        runner = self.runner()
        self.assertEqual(runner._all_scores(Config())['status'],'FAKE_CALLBACK')

    def test_both_branches_are_requested_regardless_of_transfer_choice(self):
        runner = self.runner(); runner.configs = [Config(transfer='route')]
        self.assertEqual(runner.final_comparison()[0]['status'],'UNAVAILABLE')
        self.assertEqual(runner.calls,[])

    def test_new_recipe_is_not_excluded(self):
        runner = self.runner(); runner.configs = [Config(time_width=1),Config(alpha=0)]
        self.assertTrue(all(r['status']=='FAKE_CALLBACK' for r in runner.final_comparison()))
        self.assertEqual(len(runner.calls),2)

    def test_changed_runtime_is_error_not_unavailable(self):
        runner = self.runner(); runner.runtime['changed']=True
        with self.assertRaises(RuntimeError): runner.final_comparison()
        self.assertEqual(runner.calls,[])

    def test_changed_source_reference_or_labels_refuses(self):
        for branch in ('X','V','S','C','attributes'):
            runner = self.runner()
            if branch=='attributes':runner.rows[0]['attributes']=['dark']
            else:runner.pins['invented'][branch]='changed'
            with self.assertRaises(RuntimeError):runner.final_comparison()
            self.assertEqual(runner.calls,[])

    def test_missing_source_refuses_instead_of_dropping_sample(self):
        runner = self.runner(); runner.rows=[]
        with self.assertRaises(RuntimeError):runner.final_comparison()

    def test_new_unexpected_failure_is_not_swallowed(self):
        class Unexpected(Base):
            def _all_scores(self,config):raise RuntimeError('unknown interruption')
        runner = self.runner(Unexpected); runner.configs=[Config(alpha=.2)]
        with self.assertRaisesRegex(RuntimeError,'unknown interruption'):runner.final_comparison()
        self.assertFalse(runner._checking_final_availability)

    def test_evidence_changes_fail_closed_before_callback(self):
        def invalid():raise RuntimeError('changed evidence')
        runner = self.runner(verify=invalid)
        with self.assertRaisesRegex(RuntimeError,'changed evidence'):runner.final_comparison()
        self.assertEqual(runner.calls,[])

    def test_scope_restored_after_success_and_failure(self):
        runner = self.runner(); runner.final_comparison()
        self.assertFalse(runner._checking_final_availability)
        self.assertEqual(runner._all_scores(Config())['status'],'FAKE_CALLBACK')

    def test_original_diagnoses_are_copied(self):
        diagnoses = fixture(); cls = availability_runner(Base, diagnoses, lambda:None)
        diagnoses[0]['config']['alpha']=.8
        self.assertEqual(cls().final_comparison()[0]['status'],'UNAVAILABLE')

    def test_unknown_slots_or_recipe_refuse(self):
        diagnoses = fixture(); diagnoses[1]['slot_id']=5
        with self.assertRaises(ValueError):availability_runner(Base, diagnoses, lambda:None)
        diagnoses = fixture(); diagnoses[1]['config']['alpha']=.7
        with self.assertRaises(ValueError):availability_runner(Base, diagnoses, lambda:None)


if __name__=='__main__':unittest.main()
