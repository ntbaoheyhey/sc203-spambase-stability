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


class TwoFrameFixture:
    shape = (2, 2)

    def __getitem__(self, key):
        return self

    def astype(self, dtype):
        return self


class ComponentStartup(unittest.TestCase):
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
                    batch.main(dict(files={}, account='fixture', components=components, rows=rows, membership=members,
                                    plan_id='synthetic', split_lock='synthetic'), working/'result')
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
