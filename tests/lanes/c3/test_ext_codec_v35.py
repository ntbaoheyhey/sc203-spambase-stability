"""Synthetic checks for the C1-161 crop, pairing, group weights and independent readback."""
import csv
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / 'src/lanes/c3'), str(ROOT / 'scripts/v29')]
import ext_codec_effects_v35 as effects
import ext_codec_verify_v35 as k4
from ext_codec_measure_v35 import full_mix
from localisation_metric_helpers import distance, sha


class OriginalVocalTest(unittest.TestCase):
    def test_independent_distance_at_original_gain(self):
        wave = np.arange(28, dtype=np.float32).reshape(-1, 2) / 100
        for other in (wave, wave * 2, wave[::-1], wave * 0):
            self.assertAlmostEqual(k4.independent_distance(wave, other), distance(wave, other), places=14)
        self.assertIsNone(k4.independent_distance(wave * 0, wave * 0))

    def test_threshold_and_missing_pair(self):
        spec = dict(pin={'models': ['z']}, energies={'s1': 1e-10, 's2': 0},
                    rows=[dict(source_id=k, credited_artist='A', track=k, upstream_stem_note='') for k in ('s1','s2')])
        rows = effects.distance_rows(spec, {}, {('s1', 'z'): 'INPUT_ERROR'})
        self.assertTrue(rows[0]['active'])
        self.assertFalse(rows[0]['eligible'])
        self.assertEqual(rows[0]['reason'], 'INPUT_ERROR')
        self.assertIn('V_BELOW_THRESHOLD', rows[1]['reason'])
        self.assertTrue(all(r['mean_delta'] is None for r in effects.effect_rows(rows, ['z'])))

    def test_pair_readback_and_artist_weighting(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            gpu = root / 'private-gpu' / 'ext_codec'
            stage = root / 'stage'
            stage.mkdir()
            before = {}
            rows = []
            energies = {}
            rng = np.random.default_rng(17)
            for i, artist in enumerate(('A', 'A', 'B', 'C')):
                sid = 'song' + str(i)
                crop = rng.uniform(-.2, .2, size=(48, 2)).astype(np.float32)
                if i == 3:
                    crop[:] = 0
                sf.write(stage / (sid + '.wav'), crop, 44100, subtype='FLOAT')
                source = dict(source_id=sid, credited_artist=artist, track=sid, upstream_stem_note='bleed' if i == 2 else '',
                              mixture_path=sid + '.wav', vocal_path=sid + '.wav', frames='48')
                source['mixture_sha256'] = source['vocal_sha256'] = sha(stage / source['vocal_path'])
                self.assertEqual(full_mix(stage, source).shape, (48,2))
                original = crop[:32].astype(np.float64)
                rows.append(source)
                energies[sid] = float(np.mean(original ** 2))
                for model in k4.MODELS:
                    folder = gpu / 'stems' / sid / model
                    folder.mkdir(parents=True)
                    c, cv = (original, original / 2) if i < 2 else (original / 2, original)
                    hashes = {}
                    for name, arr in [('C', c), ('Cv', cv)]:
                        path = folder / (name + '.wav')
                        sf.write(path, arr, 44100, subtype='FLOAT')
                        hashes[name] = sha(path)
                    pair = dict(d_clean_original=distance(c, original), d_codec_original=distance(cv, original),
                                d_codec_clean=distance(c, cv), source_id=sid, model=model, recipe='frozen',
                                vocal_sha256=source['vocal_sha256'], stem_sha256=hashes)
                    effects.write_json(folder / 'pair.json', pair)
                    before[sid, model] = pair
            spec = dict(rows=rows, energies=energies, pin={'models': list(k4.MODELS)}, design='design',
                        recipe='frozen', source='account/private-gpu')
            published = effects.distance_rows(spec, before, {})
            stats = effects.effect_rows(published, k4.MODELS)
            self.assertGreater(stats[0]['mean_delta'], .2)
            self.assertLess(abs(stats[1]['mean_delta']), 1e-8)
            self.assertEqual(stats[0]['n_paired_songs'], 3)
            self.assertEqual(stats[0]['n_paired_artists'], 2)
            effects.write_table(gpu / 'distances.csv', published)
            effects.write_table(gpu / 'effects.csv', stats)
            effects.write_json(gpu / 'result.json', dict(design='design', recipe='frozen', split='EXT',
                                                        stage='FINISHED', models=list(k4.MODELS)))
            out = root / 'verified'
            out.mkdir()
            with patch('localisation_metric_helpers.N', 32), patch.object(k4, 'FRAMES', 32):
                k4.verify(spec, root, stage, out)
                result = json.loads((out / 'result.json').read_text())
                self.assertEqual((result['n_measured'], result['n_paired'], result['n_effects_match']), (12, 9, 6))
                with (out / 'distances_k4.csv').open() as f:
                    self.assertEqual(len(list(csv.DictReader(f))), 12)
                # A changed published primary estimate must fail independent readback.
                stats[0]['mean_delta'] += .01
                effects.write_table(gpu / 'effects.csv', stats)
                with self.assertRaisesRegex(ValueError, 'K4 differs'):
                    k4.verify(spec, root, stage, out)


if __name__ == '__main__':
    unittest.main()
