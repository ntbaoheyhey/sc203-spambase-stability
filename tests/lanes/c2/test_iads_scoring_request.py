"""The attribution contrast needs a quality-matched control grid in addition to equal w."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

with patch.object(sys, 'path', [str(Path(__file__).resolve().parents[3] / 'scripts/lanes/c2'), *sys.path]):
    import request_devfit32 as requests
    from request_devfit32 import matched_iad_s_request


class MatchedControl(unittest.TestCase):
    def test_targets_correct_x_and_interpolates_in_control_strength_order(self):
        strengths = ['0000', '0250', '0500', '0750', '1000']
        correct = ['IAD_SONIC_w' + w for w in strengths]
        control = ['IAD_S_SONIC_w' + w for w in strengths]
        pairing = dict(zip(reversed(control), reversed(correct)))
        request = matched_iad_s_request(pairing)
        self.assertEqual(request['target_arms'], correct)
        self.assertEqual(request['comparator_grid'], control)
        self.assertEqual(request['quality_metric'], 'Audiobox PQ')
        self.assertEqual(request['fidelity_metrics'], ['Mel-SSIM', 'Multi-Mel-SNR'])

    def test_interior_gap_cannot_be_silently_bridged(self):
        pairing = {'IAD_S_SONIC_w' + w: 'IAD_SONIC_w' + w for w in ['0000', '0250', '0750', '1000']}
        with self.assertRaises(ValueError):
            matched_iad_s_request(pairing)

    def test_round_two_request_uses_real_pcm_matches_and_names_both_ablations(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as directory:
            root = Path(directory).resolve()
            out = root/'outputs/lanes/c2'
            folder = out/'jobs/render'
            (folder/'collected/iad-render-runtime').mkdir(parents=True)
            (out/'requests').mkdir()
            steps = ('0000', '0250', '0500', '0750', '1000')
            arms = ['IAD_PLABELS_VSTEM_SONIC_w'+w for w in steps]
            original = ['IAD_SONIC_w'+w for w in steps]
            def pin(name, digit):
                return dict(path=name+'.wav', sha256=digit*64, pcm_float32_sha256=digit*64)
            targets = {'C': pin('C', '1'), 'X': pin('X', '2')}
            items, originals, cohort = [], [], []
            for source in range(32):
                for i in range(7):
                    key, sid = f'{source}-{i}', str(source)
                    item = dict(source_id=sid, row_id=key, types=['dark'], split='DEV_FIT', inner_split='train')
                    # One off waveform differs and must be scored normally.
                    items.append(dict(item, arms={**targets, **{a:pin(a, '3' if j == 0 and (source or i) else '4')
                                                                for j, a in enumerate(arms)}}))
                    originals.append(dict(item, arms={**targets, **{a:pin(a, '3') for a in original}}))
                    cohort.append(dict(item, vocal_label='vocal', C_flac_sha256='1'*64, C_pcm_float32_sha256='1'*64,
                                       X_flac_sha256='2'*64, X_pcm_float32_sha256='2'*64))
            release = dict(rows=cohort, split_lock_sha256='split')
            spec = dict(api='v1', scorer_commit='scorer', gate_eligible=False, split='DEV_FIT',
                        split_lock_sha256='split', candidate_arms=arms, items=items,
                        renderer_provenance={'checkpoint_sha256':'round2'})
            (folder/'manifest.json').write_text(json.dumps({'kernel_ref':'owner/render'}))
            (folder/'collected/iad-render-runtime/progress.json').write_text(json.dumps(
                {'segments':[{'scoring_request':'part.json'}]}))
            ref = dict(spec, candidate_arms=original, items=originals, kernel_sources=['owner/round1'],
                       renderer_provenance={'checkpoint_sha256':'round1'})
            (out/'requests/e3.json').write_text(json.dumps(ref))
            def build_part(part):
                (folder/'collected/part.json').write_text(json.dumps(part))
                with patch.multiple(requests, ROOT=root, OUT=out, JOBS=out/'jobs'), \
                     patch.object(requests, 'cohort_release', return_value=(release, 'digest')):
                    return requests.build(['render'], include_original=False, correct_x_request='e3.json')

            request = build_part(spec)
            self.assertEqual(request['items'][0]['paired_correct_x'], {})
            self.assertEqual(set(request['items'][7]['paired_correct_x']), {arms[0]})
            self.assertEqual(request['items'][7]['arms'][arms[0]]['kernel_ref'], 'owner/render')
            self.assertEqual(request['items'][7]['arms']['C']['kernel_ref'], requests.WAVES)
            comparison = request['requested_comparisons']
            self.assertEqual(comparison['reference']['per_strength'][arms[0]], original[0])
            self.assertEqual(comparison['round2_ablation']['target_grid'], arms)
            selection = comparison['operating_point']
            self.assertEqual(selection['target_arms'], arms[1:])
            self.assertEqual((selection['decision'], selection['panel'], selection['draws'], selection['seed']),
                             ('C2-141', 'FOCUS_union', 10000, 20261120))
            self.assertEqual((selection['fixed_control'], selection['fixed_control_w']), ('DFT0_SONIC', 1))
            self.assertTrue(comparison['round2_ablation']['controls']['H-C1'][0].startswith('IAD_PNULL_VSTEM'))
            self.assertTrue(comparison['round2_ablation']['controls']['H-C2'][0].startswith('IAD_PLABELS_VNULL'))
            for contrast, control_grid in comparison['round2_ablation']['controls'].items():
                with self.subTest(contrast=contrast):
                    names = dict(zip(arms, control_grid))
                    control_items = [dict(item, arms={names.get(k, k): v for k, v in item['arms'].items()})
                                     for item in items]
                    control = build_part(dict(spec, candidate_arms=control_grid, items=control_items))
                    self.assertNotIn('operating_point', control['requested_comparisons'])
                    self.assertEqual(control['requested_comparisons']['round2_ablation']['target_grid'], arms)
