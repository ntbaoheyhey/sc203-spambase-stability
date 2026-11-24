"""Kaggle-only aggregation safeguards for K7 artificial splice exclusions."""
import unittest
from pathlib import Path
from stitch_aggregate import index_rows, delta_summary, summary_scope
from stitch_contract import SR


class StitchAggregateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): assert Path('/kaggle/input').exists()

    def row(self, sid='0', arm='L10', **kw):
        return dict(source_id=sid, arm=arm, aligned=False, region='sec_29',
                    kind='native1s', start=29*SR, stop=30*SR, mechanism_eligible=False, **kw)

    def test_duplicate_source_window_rejected(self):
        row=self.row()
        with self.assertRaises(AssertionError): index_rows([row,row], ['0'], ['L10'])

    def test_false_eligibility_rejected(self):
        row=self.row(); row['mechanism_eligible']=True
        with self.assertRaises(AssertionError): index_rows([row], ['0'], ['L10'])

    def test_splices_remain_diagnostics_and_whole(self):
        _,regions=index_rows([self.row()], ['0'], ['L10'])
        self.assertEqual(summary_scope(regions['sec_29']), 'splice_diagnostic_only')
        self.assertEqual(summary_scope(dict(kind='whole',mechanism_eligible=False)), 'whole_including_artificial_splices')
        self.assertEqual(summary_scope(dict(kind='context10s',mechanism_eligible=True)), 'mechanism')
        self.assertEqual(summary_scope(dict(kind='target_mean',mechanism_eligible=True)), 'mean_of_nine_locked_splice_free_windows')

    def test_source_pairing_and_missingness(self):
        records=[self.row('0','L10',pq=2.),self.row('0','E10',pq=3.),
                 self.row('1','L10',pq=3.),self.row('1','E10',pq=5.),
                 self.row('2','L10',pq=1.),self.row('2','E10',pq=float('nan'))]
        rows,_=index_rows(records, ['0','1','2'], ['L10','E10'])
        result=delta_summary(rows, ['0','1','2'], 'E10','L10',False,'sec_29','pq')
        self.assertEqual(result['n'],2);self.assertEqual(result['mean'],1.5)
        self.assertEqual(result['missing_sources'],['2']);self.assertEqual(result['unit'],'source')


if __name__=='__main__': unittest.main()
