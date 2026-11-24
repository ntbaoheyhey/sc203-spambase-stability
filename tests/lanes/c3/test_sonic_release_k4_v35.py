"""Protect the C1-233 paired cohort and keep the early mixture subset out of the vocal release."""
import csv
import io
from pathlib import Path
import sys
import unittest
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT/'src/lanes/c3'), str(ROOT/'scripts/lanes/c3')]
from sonic_release_k4_v35 import MODELS, common_membership, compare_tables
from run_sonic_release_k4_v35 import released_csv


class ReleaseChecks(unittest.TestCase):
    def test_equal_counts_on_different_rows_do_not_certify_a_quartet(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'membership.csv'
            with path.open('w', newline='') as stream:
                writer = csv.writer(stream)
                writer.writerow(['analysis','panel','weighting','separator','included','row_id','source_id'])
                for model in MODELS:
                    row = 'second' if model=='scnet_small' else 'first'
                    writer.writerow(['localisation','vocal','equal_track_all',model,'True',row,'song'])
            with self.assertRaisesRegex(ValueError, 'different paired rows'):
                common_membership(path)

    def test_a_missing_point_cannot_be_replaced_by_a_conditional_bound(self):
        with TemporaryDirectory() as tmp:
            parent, replay = (Path(tmp)/name for name in ('original.csv','replay.csv'))
            header = 'panel,endpoint,weighting,oriented_effect,ci95_low,n_cross\n'
            parent.write_text(header+'comp,mmsnr,equal_track_all,,0.5,2\n')
            replay.write_text(header+'comp,mmsnr,equal_track_all,0.5,0.5,2\n')
            with self.assertRaisesRegex(ValueError, 'oriented_effect'):
                compare_tables(parent,replay,1)

    def test_partial_e001_mix_is_excluded_from_the_method_vocal_file(self):
        output = io.StringIO(newline='')
        writer = csv.writer(output)
        writer.writerow(['panel','weighting','endpoint','separator','n_variants'])
        writer.writerow(['focus_union','equal_track_all','mmsnr','',141])
        for model in MODELS:
            for panel in ('vocal','dark','xband','comp','volume','single'):
                for weighting in ('equal_track_all','equal_credit','equal_track_credit_known'):
                    writer.writerow([panel,weighting,'d_to_C',model,126])
        raw = output.getvalue().encode()
        name, subset = released_csv('vocal','matched.csv',raw)
        self.assertEqual(name,'method_vocal_matched_e001.csv')
        released = list(csv.DictReader(io.StringIO(subset.decode())))
        self.assertEqual((len(released),{r['endpoint'] for r in released}),(54,{'d_to_C'}))
        self.assertEqual(released_csv('r11','matched.csv',raw)[1], raw)


if __name__ == '__main__':
    unittest.main()
