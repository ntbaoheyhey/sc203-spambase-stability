"""Synthetic release checks for the reserved selector, timing, reuse and private audience."""
from argparse import Namespace
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/lanes/c3'))
import run_sonic_selector_v35 as selector
from account_pool_c3 import validate_output_audience


class SelectorRelease(unittest.TestCase):
    def test_c1_203_reader_can_receive_only_the_registered_native_stage(self):
        stage = 'cementtttt/sc203-c3-v34-val-selector-stage24-r1'
        reader = {'hngnguynqucc'}
        lease = dict(version=4, authority='C1', leases={'C2': list(reader), 'C3': ['cementtttt'], 'C4': []})
        validate_output_audience(lease, 'kernel', stage, reader)
        for target in (stage.replace('r1', 'r2'), stage.replace('stage24', 'pr5-24'),
                       'cementtttt/sc203-c3-v34-val-eval-pr5-e001-r1'):
            with self.subTest(target=target), self.assertRaises(AssertionError):
                validate_output_audience(lease, 'kernel', target, reader)
        with self.assertRaises(AssertionError):
            validate_output_audience(dict(lease, version=3), 'kernel', stage, reader)

    def test_only_registered_selector_readers_can_receive_pr5(self):
        lease = dict(version=4, authority='C1', leases={'C2': ['doanemily','sirvesta128'], 'C3': ['lquangnhtt'],
                                                       'C4': ['hoangan269']})
        ref = 'lquangnhtt/sc203-c3-v34-val-selector-pr5-24-r1'
        validate_output_audience(lease, 'kernel', ref, {'doanemily', 'hoangan269'})
        validate_output_audience(lease, 'kernel', ref.replace('pr5-24', 'stage24'), {'doanemily'})
        primary = 'lquangnhtt/sc203-c3-v34-val-eval-pr5-e002-e004-r1'
        validate_output_audience(lease, 'kernel', primary, {'doanemily','hoangan269'})
        for kind, target, viewers in [('kernel', ref, {'sirvesta128'}), ('dataset', ref, {'doanemily'}),
                                      ('kernel', ref.replace('pr5-24', 'stage307'), {'doanemily'}),
                                      ('kernel', ref.replace('pr5-24', 'pr5-307'), {'hoangan269'}),
                                      ('kernel', primary.replace('e004','e013'), {'hoangan269'}),
                                      ('kernel', primary, {'sirvesta128'}),
                                      ('kernel', 'lquangnhtt/sc203-c3-v34-val-native-x-e001-r1', {'doanemily','hoangan269'})]:
            with self.assertRaises(AssertionError):
                validate_output_audience(lease, kind, target, viewers)

    def test_release_validates_timing_reused_ref_and_missing_rows_before_sharing(self):
        owner = 'lquangnhtt'
        prior = owner + '/sc203-c3-v34-val-selector-pr5-24-r1'
        slug = 'sc203-c3-v34-val-selector-pr5-24-r2'
        current = owner + '/' + slug
        args = Namespace(owner=owner, name=slug, viewer=['doanemily','hoangan269'])
        base = [dict(source_id='42', row_id=f'42_deg{i}', types=['dark'], prompt='restore') for i in (1, 2)]
        ready = dict(base[0], status='READY', reason='', timing_ref=prior,
                     input_io_s=.1, pr5_inference_s=.8, output_io_s=.2, row_wall_s=1.1)
        for role, name in [('x','X.flac'),('s','S.wav'),('latent','latents.npz')]:
            ready[role] = dict(ref=prior, version=1, path='selector_pr5/items/42_deg1/'+name, sha256='8'*64)
        pending = dict(base[1], status='PENDING', reason='NOT_STAGED')
        manifest = dict(design_commit=selector.DESIGN, pipeline_sha256=selector.PIPELINE_SHA,
                        role=selector.ROLE, dataset_revision=selector.REV, scoring_support=[0,1320960],
                        roster_sha256='a'*64, ref=current, version=1, n_ready=1, rows=[ready, pending])
        with tempfile.TemporaryDirectory() as directory, patch.object(selector,'OUT',Path(directory)), \
                patch('guard_c3.guard'), patch('account_pool_c3.grant_outputs') as grant:
            path = Path(directory) / slug / 'manifest.json'
            path.parent.mkdir()
            def release():
                path.write_text(json.dumps(dict(manifest,status='PARTIAL')))
                selector.release_render(args, dict(rows=base), 'a'*64)
            release()
            grant.assert_called_once_with(args.viewer, kernels=sorted([prior, current]))
            for field, value in [('row_wall_s', 1.3), ('source_id', '99'), ('timing_ref', current)]:
                with self.subTest(field=field), patch.dict(ready, {field:value}), self.assertRaises(ValueError):
                    release()
            with patch.dict(pending, {'reason':''}), self.assertRaises(ValueError):
                release()
            self.assertEqual(grant.call_count, 1)


if __name__ == '__main__':
    unittest.main()
