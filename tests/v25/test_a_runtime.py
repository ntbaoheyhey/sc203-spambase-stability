import copy
import unittest
from a_runtime_stats import bind_rows, summarize


def fixture():
    configs = [dict(id='O00', params=dict(steps=32)), dict(id='O01', params=dict(steps=16))]
    cohort = [dict(id='item'+str(i), source_id='source'+str(i), official_split='train') for i in range(4)]
    projection = dict(configs=[dict(c, selected_item_ids=[r['id'] for r in cohort], reused={}) for c in configs])
    rows = []
    for c in configs:
        for i, item in enumerate(cohort):
            rows.append(dict(config_id=c['id'], params=c['params'], item_id=item['id'], source_id=item['source_id'],
                official_split='train', origin='sweep', file=c['id']+'/'+item['id']+'.wav', sha256='a'*64,
                result_sha256='b'*64, source_job='locked-job', kernel_ref='owner/sc203-fixture',
                run_id=c['id']+str(i), engine_wall_s=10.+i+(2. if c['id']=='O01' else 0.), load_s=3., export_s=2.))
    return rows, configs, cohort, projection


class RuntimeAcceptance(unittest.TestCase):
    def run_summary(self, rows, configs, cohort, projection):
        return summarize(bind_rows(rows, configs, cohort, projection), configs, [r['source_id'] for r in cohort])

    def test_raw_wall_includes_load_but_not_export(self):
        rows, configs, cohort, projection = fixture()
        for row in rows: row['engine_wall_s'] = 10.
        result = self.run_summary(rows, configs, cohort, projection)['configs']['O00']
        self.assertEqual(result['engine_wall_s'], dict(mean=10., median=10., ci95=[10.,10.], n_sources=4))
        self.assertEqual(result['load_s']['mean'], 3.)
        self.assertEqual(result['export_s']['mean'], 2.)
        self.assertEqual(result['n_lazy_load_rows'], 4)

    def test_pairing_is_source_based(self):
        rows, configs, cohort, projection = fixture()
        result = self.run_summary(list(reversed(rows)), configs, cohort, projection)
        self.assertEqual(result['configs']['O01']['paired_delta_vs_O00_s']['ci95'], [2.,2.])
        self.assertEqual(result['configs']['O00']['paired_delta_vs_O00_s']['mean'], 0.)

    def test_incomplete_never_extrapolates(self):
        rows, configs, cohort, projection = fixture()
        result = self.run_summary(rows[1:], configs, cohort, projection)
        self.assertEqual(result['configs']['O00']['n_sources'], 3)
        self.assertNotIn('engine_wall_s', result['configs']['O00'])
        self.assertIsNone(result['configs']['O01']['paired_delta_vs_O00_s'])

    def test_duplicate_rejected(self):
        rows, configs, cohort, projection = fixture()
        with self.assertRaises(AssertionError): bind_rows(rows+[rows[0]], configs, cohort, projection)

    def test_identity_mismatch_rejected(self):
        for key, value in [('source_id','unknown'), ('item_id','unknown'), ('official_split','test'), ('params',dict(steps=99))]:
            rows, configs, cohort, projection = fixture()
            rows[0][key] = value
            with self.subTest(key=key), self.assertRaises(AssertionError): bind_rows(rows, configs, cohort, projection)

    def test_invalid_timing_rejected(self):
        for key, value in [('engine_wall_s',float('nan')), ('engine_wall_s',float('inf')), ('export_s',-1.), ('load_s',11.)]:
            rows, configs, cohort, projection = fixture()
            rows[0][key] = value
            with self.subTest(key=key), self.assertRaises(AssertionError): bind_rows(rows, configs, cohort, projection)

    def test_pilot_alias_exact_hash_and_params(self):
        rows, configs, cohort, projection = fixture()
        original = rows[0]
        projection['configs'][0]['reused'] = {original['item_id']:dict(file=original['file'],sha256=original['sha256'])}
        rows[0] = dict(original, origin='pilot', config_id='pilot-label')
        before = copy.deepcopy(rows)
        bound = bind_rows(rows, configs, cohort, projection)
        self.assertEqual(bound[0]['config_id'], 'O00')
        self.assertEqual(bound[0]['inference_config_id'], 'pilot-label')
        self.assertEqual(before, rows)
        rows[0]['sha256'] = 'c'*64
        with self.assertRaises(AssertionError): bind_rows(rows, configs, cohort, projection)

    def test_deterministic_and_no_selection(self):
        rows, configs, cohort, projection = fixture()
        a = self.run_summary(rows, configs, cohort, projection)
        b = self.run_summary(rows, configs, cohort, projection)
        self.assertEqual(a, b)
        self.assertFalse(a['selection'] or a['causal_speed_claim'] or a['fanova_run'])


if __name__ == '__main__': unittest.main()
