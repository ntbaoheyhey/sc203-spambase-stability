"""Kaggle-only schema and blinded-order fixtures; these do not validate hearing."""
import json
from pathlib import Path
import unittest
from machine_ears import KEYS,SYMMETRIC,parse_verdict,canonical_scores


class SchemaTests(unittest.TestCase):
    def test_complete_schema(self):
        value={k:'SAME' for k in KEYS}
        self.assertEqual(parse_verdict(json.dumps(value)),value)
        self.assertEqual(canonical_scores(value,'A'),{k:0 for k in KEYS})

    def test_missing_and_invented_fields_are_missing(self):
        self.assertIsNone(parse_verdict('{}'))
        self.assertIsNone(parse_verdict(json.dumps({k:'YES' for k in KEYS})))
        self.assertIsNone(parse_verdict('not JSON'))

    def test_swapped_slots_preserve_candidate_direction(self):
        a={k:'A' for k in KEYS};b={k:'B' for k in KEYS}
        self.assertEqual(canonical_scores(a,'A'),canonical_scores(b,'B'))
        self.assertEqual(canonical_scores(a,'A'),{k:1 for k in KEYS})
        self.assertEqual(canonical_scores(a,'B'),{k:1 if k in SYMMETRIC else -1 for k in KEYS})


if __name__=='__main__':
    assert Path('/kaggle/input').exists(),'Tests are Kaggle-only'
    unittest.main()
