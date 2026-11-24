"""Regression for model-weight lookup and progress writes in one multi-component run."""
import hashlib
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from src.lanes.c3 import devfit32_batch_v34 as batch
from src.lanes.c3.refresh_devfit32_v34 import read_prior_clap


class TwoFrameFixture:
    shape = (2, 2)

    def __getitem__(self, key):
        return self

    def astype(self, dtype):
        return self


class ComponentStartup(unittest.TestCase):
    def test_original_clap_vectors_require_matching_source_support_and_file(self):
        base = dict(source_id='s', row_id='v1', score_support=[0,1320960],
                    clap_recipe='C1_music_audioset_epoch15; pinned')
        old_clean = dict(base, clean_pin={'sha256':'clean'}, embedding=[.25]*512)
        old_s = dict(base, arm='S', audio_pins={'S':{'sha256':'s-wave'}}, clap_embedding=[.5]*512)
        with tempfile.TemporaryDirectory() as dest:
            root = Path(dest)
            original = root/'original'/'results'
            original.mkdir(parents=True)
            (original/'result.json').write_text(json.dumps(dict(status='COMPLETE', split_lock_sha256='lock',
                                                               rows=[old_clean, old_s])))
            bindings = {'owner/original':dict(path='results/result.json',
                         bindings=[['v1','S','v1','s-wave'],['v2','C','v1','clean']])}
            members = {'v1':{'source_id':'s'},'v2':{'source_id':'s'}}
            found = read_prior_clap(root, bindings, members, 'lock')
            self.assertEqual(found, {('v1','S'):[.5]*512, ('v2','C'):[.25]*512})
            members['v2']['source_id'] = 'other'
            with self.assertRaises(AssertionError):
                read_prior_clap(root, bindings, members, 'lock')
            members['v2']['source_id'] = 's'
            bindings['owner/original']['bindings'][0][-1] = 'different-file'
            with self.assertRaises(AssertionError):
                read_prior_clap(root, bindings, members, 'lock')

    def test_each_component_finishes_after_checkpoint_creation(self):
        pins = [{'repo': 'facebook/audiobox-aesthetics'}, {'repo': 'lukewys/laion_clap'}]
        resolve_weights = Mock(side_effect=['pq-weights', 'clap-weights'])
        pq = Mock()
        pq.forward.return_value = [{'PQ': 7.5}]
        metric_runtime = SimpleNamespace(checkpoint=resolve_weights, load_pq=Mock(return_value=pq),
                                         load_clap=Mock(return_value=lambda wave: [0.25]*512))
        fast = Mock()
        fast.score.return_value = dict(mel_ssim=1., kl=0., lsd={'value':0.}, mmsnr={'value':20.},
                                       attributes={'metrics':{}})
        fast_factory = Mock(return_value=fast)
        modules = {
            'src.lanes.c3.eval.scorer_v33': SimpleNamespace(
                configure_runtime=lambda *a, **kw: {'metric_pins':pins}, Scorer=fast_factory, FRAMES=2, RATE=44100),
            'metric_runtime': metric_runtime,
            'stage_metric_cache': SimpleNamespace(main=lambda pins: None),
            'numpy': SimpleNamespace(isfinite=lambda value: SimpleNamespace(all=lambda: True), float64=float),
            'soundfile': SimpleNamespace(read=lambda *a, **kw: (TwoFrameFixture(),44100), write=lambda *a, **kw: None),
            'torch': SimpleNamespace(set_num_threads=lambda n: None),
            'ablation_metrics': SimpleNamespace(Extras=lambda *a: SimpleNamespace(visqol=lambda *args: {'value':4.})),
        }
        initial_cwd, initial_path = Path.cwd(), list(sys.path)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root/'input'/'render').mkdir(parents=True)
            (root/'input'/'render'/'example').write_bytes(b'synthetic')
            pin = dict(path='render/example', sha256=hashlib.sha256(b'synthetic').hexdigest())
            members, rows = {}, {}
            components = ['pq', 'fast', 'visqol', 'clap']
            for source in range(32):
                for variant in range(7):
                    key = f'{source}-{variant}'
                    members[key] = {'source_id':str(source)}
                    rows[key] = dict(clean=pin, x=pin, arms={'fixture':dict(pin, components=components if key=='0-0' else [])})
            working = root/'working'
            working.mkdir()
            try:
                os.chdir(working)
                with patch.dict(sys.modules, modules):
                    spec = dict(files={}, account='fixture', components=components, rows=rows, membership=members,
                                plan_id='synthetic', split_lock='synthetic')
                    batch.main(spec, working/'result')
                    old = root/'input'/'previous'/'batch_v34'
                    old.mkdir(parents=True)
                    measured = (working/'result'/'scores.jsonl').read_text().splitlines(keepends=True)
                    (old/'scores.jsonl').write_text(''.join(measured[:3]))
                    batch.main(dict(spec,resume='fixture/previous',run_components=['visqol']),working/'recovered')
                    recovered = json.loads((working/'recovered'/'result.json').read_text())
                    self.assertEqual((recovered['complete'],recovered['requested'],recovered['status']), (1,1,'COMPLETE'))
                    self.assertEqual((working/'recovered'/'scores.jsonl').read_text(),measured[2])
                    batch.main(dict(spec,resume='fixture/unavailable',scalar_resume=''.join(measured[:3]),
                                    run_components=['visqol']),working/'from_scalars')
                    scalar_result=json.loads((working/'from_scalars/result.json').read_text())
                    self.assertEqual((scalar_result['inherited_components'],scalar_result['complete']), (1,1))
                    self.assertEqual((working/'from_scalars/scores.jsonl').read_text(),measured[2])
                    other_wave = b'different reference'
                    (root/'input'/'render'/'other').write_bytes(other_wave)
                    other = dict(path='render/other',sha256=hashlib.sha256(other_wave).hexdigest())
                    additional = dict(rows)
                    for key, clean in [('0-1',pin),('0-2',other)]:
                        additional[key] = dict(clean=clean,x=pin,arms={'fixture':dict(pin,components=['visqol'])})
                    visqol = Mock(return_value={'value':3.25})
                    extra = SimpleNamespace(Extras=lambda *args: SimpleNamespace(visqol=visqol))
                    with patch.dict(sys.modules, {'ablation_metrics':extra}), patch.object(
                            modules['src.lanes.c3.eval.scorer_v33'],'Scorer',return_value=SimpleNamespace(engine=None)):
                        batch.main(dict(spec,rows=additional,resume='fixture/previous',run_components=['visqol']),
                                   working/'reused')
                    reuse = json.loads((working/'reused'/'result.json').read_text())
                    self.assertEqual((reuse['complete'],reuse['inherited_components'],
                                      reuse['new_rows_reusing_identical_visqol_pair']), (3,1,1))
                    self.assertEqual(visqol.call_count,1)
                    added=[json.loads(line)['values']['visqol']
                           for line in (working/'reused'/'scores.jsonl').read_text().splitlines()]
                    self.assertEqual(added,[4.,4.,3.25])
                    interrupted = working/'interrupted'
                    with patch.object(batch, 'load_quality_model', side_effect=[pq, RuntimeError('CLAP startup')]):
                        with self.assertRaisesRegex(RuntimeError, 'CLAP startup'):
                            batch.main(dict(spec, components=['pq','clap']), interrupted)
                    partial = json.loads((interrupted/'result.json').read_text())
                    self.assertEqual((partial['status'], partial['complete'], partial['requested']), ('PARTIAL',1,2))
                    self.assertEqual(json.loads((interrupted/'scores.jsonl').read_text())['component'], 'pq')
            finally:
                os.chdir(initial_cwd)
                sys.path[:] = initial_path
            result = json.loads((working/'result'/'result.json').read_text())
            data = [json.loads(line) for line in (working/'result'/'scores.jsonl').read_text().splitlines()]
        self.assertEqual((result['status'],result['complete'],result['requested']),('COMPLETE',4,4))
        self.assertEqual([row['component'] for row in data],components)
        self.assertEqual(data[0]['values'], {'pq':7.5})
        self.assertEqual(resolve_weights.call_count,2)
        metric_runtime.load_pq.assert_called_once_with('pq-weights')
        metric_runtime.load_clap.assert_called_once_with('clap-weights')
        self.assertEqual(fast_factory.call_count,1)


if __name__ == '__main__':
    unittest.main()
