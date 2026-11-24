"""Kaggle-only provenance fixtures for combining Phase A score tables."""
from copy import deepcopy
import unittest
import json
from pathlib import Path
from a_score_identity import verified_rows, projection_aliases


class IdentityTests(unittest.TestCase):
    def setUp(self):
        self.expected = {str(i):dict(source_id=str(i),specifics=['noise'],group='noise',vocal_class='vocal') for i in range(4)}
        self.entries = [dict(config_id='pilot',item_id=str(i),sha256='hash'+str(i),params={'seed':0}) for i in range(4)]
        self.rows = [dict(config_id='pilot',item_id=str(i),source_id=str(i),audio_sha256='hash'+str(i),
                          params={'seed':0},attributes=['noise'],group='noise',vocal_class='vocal',
                          scores={'pq':7.1},clean={'pq':8.},input={'pq':5.}) for i in range(4)]
        self.projection = dict(configs=[dict(id='O01',params={'seed':0},reused={str(i):{'sha256':'hash'+str(i)} for i in range(4)})])
        self.aliases = projection_aliases(self.entries,self.projection)

    def test_alias_preserves_scores_and_original(self):
        original = deepcopy(self.rows)
        rows = verified_rows(self.rows,self.entries,self.expected,self.aliases)
        self.assertEqual(self.rows,original)
        self.assertEqual({r['config_id'] for r in rows},{'O01'})
        for a,b in zip(rows,original):
            self.assertEqual(a['inference_config_id'],'pilot')
            for key in ['scores','clean','input','audio_sha256','params']:
                self.assertEqual(a[key],b[key])

    def test_regular_identity_unchanged(self):
        self.assertEqual(verified_rows(self.rows,self.entries,self.expected),self.rows)

    def test_wrong_projection_rejected(self):
        for key,value in [('sha256','wrong'),('params',{'seed':1})]:
            entries=deepcopy(self.entries);entries[0][key]=value
            with self.subTest(key=key),self.assertRaises(AssertionError):
                projection_aliases(entries,self.projection)

    def test_provenance_mismatch_rejected(self):
        for key,value in [('source_id','unknown'),('audio_sha256','wrong'),('params',{'seed':1}),
                          ('attributes',['other']),('group','other'),('vocal_class','no_vocal')]:
            rows=deepcopy(self.rows);rows[0][key]=value
            with self.subTest(key=key),self.assertRaises(AssertionError):
                verified_rows(rows,self.entries,self.expected,self.aliases)

    def test_missing_duplicate_and_unused_alias_rejected(self):
        for rows in [self.rows[:-1],self.rows[:3]+self.rows[:1]]:
            with self.assertRaises(AssertionError):
                verified_rows(rows,self.entries,self.expected,self.aliases)
        aliases=deepcopy(self.aliases);aliases[0]['item_id']='unseen'
        with self.assertRaises(AssertionError):
            verified_rows(self.rows,self.entries,self.expected,aliases)

    def test_alias_hash_and_params_rejected(self):
        for key,value in [('sha256','wrong'),('params',{'seed':2})]:
            aliases=deepcopy(self.aliases);aliases[0][key]=value
            with self.assertRaises(AssertionError):
                verified_rows(self.rows,self.entries,self.expected,aliases)

    def test_ambiguous_projection_rejected(self):
        projection=deepcopy(self.projection)
        duplicate=deepcopy(projection['configs'][0]);duplicate['id']='O00'
        projection['configs'].append(duplicate)
        with self.assertRaises(AssertionError):
            projection_aliases(self.entries,projection)

    def test_actual_pilot_is_O00_and_complement_is_disjoint(self):
        fixture=json.loads(Path('real_identity_fixture.json').read_text())
        aliases=projection_aliases(fixture['entries'],fixture['projection'])
        self.assertEqual({r['to_config_id'] for r in aliases},{'O00'})
        self.assertEqual({r['params']['steps'] for r in aliases},{10})
        scored={(r['to_config_id'],r['item_id']) for r in aliases}
        all_reused={(c['id'],item) for c in fixture['projection']['configs'] for item in c['reused']}
        remaining=all_reused-scored
        self.assertEqual(len(remaining),32)
        self.assertEqual({c for c,_ in remaining},{f'O{i:02d}' for i in range(1,9)})
        self.assertEqual(len(all_reused),36)
        self.assertFalse(scored & remaining)


if __name__=='__main__':
    unittest.main()
