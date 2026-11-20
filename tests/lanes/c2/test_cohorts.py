"""Metadata-only tests protecting source isolation and assignment stability."""
from pathlib import Path
import sys
import unittest
from collections import Counter

sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'scripts/lanes/c2'))
from lock_cohorts import select_sources


class CohortTests(unittest.TestCase):
    def test_multiple_variants_never_cross_roles_and_input_order_is_irrelevant(self):
        rows={str(i):[dict(source_id=str(i),row_id=f'{i}_deg{j}',degradation=kind)
            for j,kind in enumerate(['mic','real','clip','mic'])] for i in range(2000)}
        dev,confirm,_=select_sources(rows)
        self.assertFalse({r['source_id'] for r in dev}&{r['source_id'] for r in confirm})
        self.assertEqual(len({r['source_id'] for r in dev+confirm}),384)
        self.assertEqual(Counter(r['degradation'] for r in confirm),{'mic':80,'real':80,'clip':80})
        reversed_rows={sid:list(reversed(items)) for sid,items in reversed(list(rows.items()))}
        self.assertEqual(select_sources(reversed_rows),(dev,confirm,select_sources(rows)[2]))

    def test_insufficient_type_cannot_be_replaced_with_another(self):
        rows={str(i):[dict(source_id=str(i),row_id=f'{i}_deg1',degradation='mic')] for i in range(400)}
        with self.assertRaisesRegex(AssertionError,'Insufficient'):
            select_sources(rows)


if __name__=='__main__':
    unittest.main()
