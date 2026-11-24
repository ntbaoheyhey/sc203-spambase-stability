"""Planted halving boundaries and source weighting; no research audio."""
import unittest
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
from unittest.mock import patch
import numpy as np
import soundfile as sf
import g3_worker as worker
from g3_design import grid
from g3_worker import candidates, rank_survivors, source_mean, feasibility, config_id


def summaries(values):
    return [dict(config=grid()[i], config_index=i, config_id=config_id(grid()[i]),
            source_mean_ssim=value, source_mean_pq=7.+i/10,
            feasibility=dict(passed=True)) for i, value in enumerate(values)]


class Halving(unittest.TestCase):
    def test_boundary_ties_stay_alive(self):
        rows = summaries([.9, .8, .8, .7])
        alive = candidates(rows, 2)
        self.assertEqual([r['config_index'] for r in alive], [0, 1, 2])
        self.assertEqual([r['config_index'] for r in rank_survivors(alive, 2)], [0, 2])

    def test_failed_fit_cannot_win(self):
        rows = summaries([.99, .8, .7]); rows[0]['feasibility']['passed'] = False
        self.assertEqual(candidates(rows, 1)[0]['config_index'], 1)
        for r in rows: r['feasibility']['passed'] = False
        self.assertEqual(candidates(rows, 1), [])

    def test_primary_rank_precedes_pq(self):
        rows = summaries([.8, .81]); rows[0]['source_mean_pq'] = 10
        self.assertEqual(rank_survivors(rows, 1)[0]['config_index'], 1)
        self.assertEqual(len({config_id(c) for c in grid()}), 27)

    def test_equal_complete_sources_and_feasibility(self):
        rows = [dict(source_id=source, scores={'M1':{'ssim':value}},
                    fit=dict(fitted=True, converged=True, seconds=1))
                for source, value in [('a', .2), ('b', .8)] for _ in range(7)]
        self.assertAlmostEqual(source_mean(rows, 'ssim'), .5)
        self.assertTrue(feasibility(rows)['passed'])
        with self.assertRaises(AssertionError): source_mean(rows[:-1], 'ssim')
        rows[0]['fit']['seconds'] = 61
        self.assertFalse(feasibility(rows)['passed'])

    def test_three_rungs_reuse_prior_fits_and_metric_requests(self):
        """Exercise real files/seals with fake fits/metrics; no model is loaded."""
        original_cwd = Path.cwd()
        computed = set(); fit_calls = []
        digest = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
        def save(path, value):
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            Path(path).write_text(json.dumps(value))
        class Engine:
            binding = 'synthetic-binding'
            def __init__(self, spec): pass
            def score(self, audio, clean, attrs, kind):
                request = dict(audio=digest(audio), clean=digest(clean) if clean else None,
                               attributes=attrs, kind=kind, runtime=self.binding)
                key = hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()
                folder = Path('metrics')/key
                if (folder/'result.json').exists():
                    return json.loads((folder/'result.json').read_text())['value']
                if key in computed: raise AssertionError('Repeated metric computation')
                computed.add(key)
                value = float(sf.read(audio)[0].mean())
                value = {'ssim':value} if kind == 'cheap' else [value, 1.] if kind == 'clap' else value
                save(folder/'intent.json', request)
                save(folder/'result.json', dict(request=request, value=value))
                save(folder/'complete.json', dict(result_sha256=digest(folder/'result.json')))
                return value
        def fit(x, v, s, labels, **config):
            # The fixture's clean signal is 0.9; none may reach the fitter.
            self.assertLess(max(x.max(), v.max(), s.max()), .5)
            fit_calls.append(config_id(config))
            adjustment = config['steps']/1000+config['loudness_weight']/10+config['envelope_weight']/100
            return x+adjustment, dict(fitted=True, converged=True, seconds=.01)
        try:
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp); attached = root/'input'; attached.mkdir()
                prepared = []; rows = []
                for i in range(24):
                    for j in range(7):
                        sid = f'{i:02d}-deg{j}'; source = f'{i:02d}'
                        row = dict(id=sid, source_id=source, role='dev-2', official_split='train', specifics=['volume'])
                        rows.append(row); pp = attached/'assets/prepared-audio'/sid
                        gp = attached/'assets/generated'/sid
                        pp.mkdir(parents=True); gp.mkdir(parents=True)
                        for name, value, folder in [('C', .9, pp), ('X', .1+i/1000+j/10000, pp),
                                                    ('V', .15, gp), ('S', .2, gp)]:
                            sf.write(folder/(name+'.wav'), np.full((128,2), value), 44100, subtype='PCM_16')
                        prepared.append(dict(row, hashes={b:dict(wav_sha256=digest(pp/(b+'.wav'))) for b in ('X','C')}))
                        save(gp/'receipt.json', dict(row, hashes={b:digest(gp/(b+'.wav')) for b in ('V','S')}))
                save(attached/'assets/prepared-audio/result.json', dict(status='COMPLETE', rows=prepared))
                def mapped(path):
                    return attached if str(path) == '/kaggle/input' else Path(path)
                os.chdir(root)
                config = grid(); earlier = None; counts = []
                for rung in range(3):
                    spec = dict(causal_decision='CODEC_G2_ALLOWED', g2_status='PASS_G2',
                        causal_analysis={}, g2_result={}, dev_manifest_sha256='synthetic',
                        rows=rows, rung=rung, configurations=config)
                    with patch.object(worker, 'Path', mapped), patch('dev_worker.Path', mapped), \
                         patch.object(worker, 'Metrics', Engine), patch.object(worker, 'FRAMES', 128), \
                         patch.object(worker, 'fit_apply', fit), patch('builtins.print'):
                        worker.main(spec)
                    result = json.loads(Path('g3-results/result.json').read_text())
                    audit = json.loads(Path('g3-results/metric-audit.json').read_text())
                    self.assertEqual(result['status'], 'COMPLETE')
                    self.assertEqual(audit['pending_intents'], 0)
                    self.assertEqual(audit['changed_imported_results'], 0)
                    counts.append(len(fit_calls)); config = [r['config'] for r in result['survivors']]
                    target = attached/f'rung-{rung}'; target.mkdir()
                    Path('g3-results').rename(target/'g3-results')
                    Path('metrics').rename(target/'metrics')
                    if earlier: shutil.move(str(earlier), root/f'archive-{rung-1}')
                    earlier = target
                self.assertEqual(counts, [27*6*7, 27*6*7+9*6*7, 27*6*7+9*6*7+3*12*7])
                self.assertEqual(len(config), 1)
        finally:
            os.chdir(original_cwd)


if __name__ == '__main__': unittest.main()
