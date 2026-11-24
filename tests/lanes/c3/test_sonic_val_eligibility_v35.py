"""Exercise the outcome-blind C1-186 filter with technical execution-grid inputs."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'src/lanes/c3'),str(ROOT/'scripts/lanes/c3')]
from check_sonic_val_eligibility_v35 import exercise
import run_sonic_val_analysis_v35 as runner


class EligibilityRelease(unittest.TestCase):
    def test_all_execution_rows_through_both_private_tables(self):
        with patch.object(runner, 'guard', side_effect=AssertionError('Offline fixture called a job guard')):
            result=exercise(draws=7)
        self.assertEqual(result['measured_outcomes_read'], 0)
        self.assertEqual(set(result['equal_to_explicit_deletion']),
                         {'localisation.csv', 'floors.csv', 'matched.csv', 'membership.csv', 'coverage.csv'})
        self.assertEqual(result['registration']['eligible']['evaluation']['variants'],2121)
        self.assertEqual(result['technical_native_x']['eligible_ready_cells'],4686)
        self.assertEqual({k:v['removed'] for k,v in result['primary_shards'].items() if v['removed']},
                         {'e007':2,'e008':7,'e009':7,'e010':2})
        self.assertEqual(result['primary_shards']['e001']['eligible_rows'],141)
        self.assertEqual(len(result['excluded_row_ids']),28)

    def test_fresh_collection_requires_amended_digest_and_exports_only_technical_coverage(self):
        owner,name='vanthinhh','sc203-c3-v34-val-tables-fixture'
        with TemporaryDirectory() as tmp, patch.object(runner,'OUT',Path(tmp)):
            folder=Path(tmp)/name;folder.mkdir()
            path=folder/'status.json'
            status=dict(ref=owner+'/'+name,execution_manifest_sha256=runner.EVALUATION_SHA,
                        summary_rows=dict(coverage=1,matched=2,membership=3))
            path.write_text(json.dumps(status))
            with patch.object(runner,'collect',return_value=('COMPLETE',{'status.json'})) as collector:
                with self.assertRaisesRegex(ValueError,'different analysis release'):
                    runner.collect_analysis(owner,name,tables=True)
                collector.assert_called_once()
                status['analysis_manifest_sha256']=runner.ANALYSIS_SHA
                path.write_text(json.dumps(status))
                collector.reset_mock()
                runner.collect_analysis(owner,name)
                self.assertEqual([call.args[2] for call in collector.call_args_list],[{'status.json'},{'coverage.csv'}])
                collector.reset_mock()
                runner.collect_analysis(owner,name,tables=True)
                self.assertEqual(collector.call_args.args[2],{'coverage.csv','matched.csv'})
                status['common_quartet'] = True
                status['summary_rows'].update(common_localisation=8,common_floors=1,localisation=8,raw_rows=5)
                path.write_text(json.dumps(status))
                collector.reset_mock()
                runner.collect_analysis(owner,name,tables=True)
                self.assertEqual(collector.call_args.args[2],{'coverage.csv','common_localisation.csv','common_floors.csv'})
                collector.reset_mock();collector.return_value=('RUNNING',set())
                runner.collect_analysis(owner,name,tables=True)
                collector.assert_called_once()
