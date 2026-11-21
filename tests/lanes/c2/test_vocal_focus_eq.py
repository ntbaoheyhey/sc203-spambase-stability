import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/lanes/c2'))
from compare_vocal_focus_eq import E3, EQ_ARM, MODELS, compare, vocal_groups


class VocalFocusEQ(unittest.TestCase):
    def test_exact_variant_mask_source_weight_and_missing_separator(self):
        items, records = [], {}
        for sid, key, label, vocal, distance in (
            ('a', 'a1', 'dark', 'vocal', 1.), ('a', 'a2', 'dark', 'vocal', 3.),
            ('b', 'b1', 'dark', 'vocal', 5.), ('c', 'c1', 'xband', 'vocal', 3.),
            ('d', 'd1', 'dark', 'instrumental', 7.),
        ):
            items.append(dict(source_id=sid, row_id=key, types=[label], vocal_label=vocal,
                              hidden_clipping=[False, 0], arms=[EQ_ARM]))
            for model in MODELS:
                records[sid, key, model, EQ_ARM] = (distance, None, key, model)
                if sid != 'c' or model != 'scnet_small':
                    records[sid, key, model, E3[1]] = (0., None, key, model)
        # Other variants of the same source may have measured scores outside C4's mask.
        for model in MODELS:
            records['a', 'outside', model, E3[1]] = (100., None, 'outside', model)
        groups = vocal_groups(dict(split='DEV_FIT', gate_eligible=False, candidate_arms=[EQ_ARM], items=items))
        indices = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        rows = list(compare(records, groups, [E3[1]], 1, lambda n: indices))
        for row in rows:
            if row['scope'] == 'dark':
                self.assertEqual((row['n_sources'], row['n_pairs'], row['eq_minus_arm']), (2, 3, 3.5))
                self.assertEqual((row['arm_closer_sources'], row['row_ids']), (2, 'a1 a2 b1'))
            else:
                self.assertEqual((row['target_sources'], row['n_sources'], row['eq_minus_arm'], row['lo']), (1, 0, None, None))


if __name__ == '__main__':
    unittest.main()
