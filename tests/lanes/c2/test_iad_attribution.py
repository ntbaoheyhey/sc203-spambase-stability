"""Exercise the donor assignment and the only changed training input."""
import unittest
from unittest.mock import Mock

from iad.conditioning import shuffled_donors, validate_condition


def donor_row(source, variant, frames=100):
    return dict(source_id=source, row_id=f'{source}_deg{variant}', degraded={'frames': frames},
                c3_record={'split': 'DEV_FIT'})


class AttributionControls(unittest.TestCase):
    def test_seeded_source_pairing_is_independent_of_row_order(self):
        rows = [donor_row(str(s), v) for s in range(32) for v in range(1, 8)]
        donors = shuffled_donors(rows, 20333)
        self.assertEqual(donors, shuffled_donors(reversed(rows), 20333))
        self.assertEqual({row['row_id'] for row in donors.values()}, set(donors))
        by_source = {}
        for row in rows:
            donor = donors[row['row_id']]
            self.assertNotEqual(donor['source_id'], row['source_id'])
            self.assertEqual(row['degraded']['frames'], donor['degraded']['frames'])
            self.assertEqual(by_source.setdefault(row['source_id'], donor['source_id']), donor['source_id'])
        self.assertNotEqual(donors, shuffled_donors(rows, 20334))

    def test_unmatched_lengths_and_other_splits_raise(self):
        rows = [donor_row('a', 1), donor_row('b', 1, frames=99)]
        with self.assertRaises(ValueError):
            shuffled_donors(rows, 1)
        rows[1]['c3_record']['split'] = 'POOL_TRAIN'
        with self.assertRaises(ValueError):
            shuffled_donors(rows, 1)

    def test_checkpoint_and_training_controls(self):
        for source, checkpoint in [('x','x'),('s_reencode','s_reencode'),('shuffled','x')]:
            validate_condition(source, 'sonic', False, checkpoint_source=checkpoint)
        for source, mode, no_x, options in [
                ('shuffled','sonic',False,{'training':True}),
                ('s_reencode','oracle',False,{}), ('s_reencode','sonic',True,{}),
                ('s_reencode','sonic',False,{'checkpoint_source':'x'}),
                ('shuffled','sonic',False,{'checkpoint_source':'s_reencode'})]:
            with self.assertRaises(ValueError):
                validate_condition(source, mode, no_x, **options)

    def test_s_reencode_switches_only_the_waveform_at_the_same_crop(self):
        import torch
        from iad.chunked_data import ChunkedAudioManifest
        from iad.nct_contract import HOP

        length = 4 * HOP
        signal = torch.arange(length).expand(2, -1)
        row = dict(clean='C', degraded='X', s_float='S', c3_record=dict(
            starts=[0], valid_samples=[length], score_support=[0,length]))
        dataset = object.__new__(ChunkedAudioManifest)
        dataset._read = Mock(side_effect={'C': signal, 'X': signal+10, 'S': signal+20}.__getitem__)
        latent = torch.arange(4).expand(1,64,-1)
        dataset.latent_chunks = Mock(return_value=latent)
        def crop(source):
            dataset.x_source = source
            return dataset.crop(row, start=HOP, frames=2, latent_source='sonic', no_x=False, chunk_index=0)
        clean, x, z = crop('x')
        dataset._read.reset_mock()
        clean_s, condition, z_s = crop('s_reencode')
        self.assertEqual([call.args[0] for call in dataset._read.call_args_list], ['C','S'])
        self.assertTrue(torch.equal(clean, clean_s) and torch.equal(z, z_s))
        self.assertTrue(torch.equal(condition, signal[:,HOP:3*HOP]+20))
        self.assertFalse(torch.equal(x, condition))


if __name__ == '__main__':
    unittest.main()
