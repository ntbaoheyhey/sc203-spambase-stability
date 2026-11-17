"""Kaggle-only fixtures for decision bounds, source binding and raw verdict."""
import base64
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
import zlib
from k7_scale_contract import scale_decision, merge_fad_shards, decode_embeddings


class K7ScaleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert Path('/kaggle/input').exists()

    def evidence(self):
        row = lambda v, lo, hi: dict(n=56, mean=v, ci95=[lo, hi])
        return ({m: row(.1, .01, .2) for m in ['pq', 'visqol']},
            {m: row(0., 0., 0.) for m in ['pq', 'visqol', 'mel_ssim', 'kl']},
            dict(row(0., 0., 0.), draws=10000, engine='pinned_reference'),
            dict(complete=True, n_sources=56))

    def decide(self, *evidence):
        return scale_decision(*evidence, item='k7', chosen='E10', baseline='L10')

    def merge_evidence(self):
        import numpy as np
        e = dict(item='k7', chosen='E10', baseline='L10', source_ids=[str(i) for i in range(8, 64)],
            selection_source_ids=[str(i) for i in range(8)], cohort_sha256='cohort', pilot_gate_sha256='gate',
            evaluator_binding='evaluator', embeddings_sha256='embeddings', pinned_fad_sha256='pinned',
            contract_sha256='contract', fad_helper_sha256='helper')
        ix = np.random.default_rng(20261117).integers(56, size=(10000, 56))
        digest = hashlib.sha256(np.asarray(ix, dtype='<i8').tobytes()).hexdigest()
        point = dict(candidate=.1, baseline=.2)
        shards = [dict(e, status='COMPLETE_K7_SCALE_FAD_SHARD', part=p, n_sources=56,
            draws=10000, seed=20261117, engine='pinned_reference', numpy_version=np.__version__,
            start=p*1000, stop=(p+1)*1000, indices_sha256=digest,
            points={a: dict(point) for a in ['raw', 'aligned']},
            records=[dict(draw=i, raw=dict(point, delta=-.1), aligned=dict(point, delta=-.1))
                     for i in range(p*1000, (p+1)*1000)]) for p in range(10)]
        return shards, e

    def test_both_frozen_contrasts_can_win(self):
        self.assertEqual(self.decide(*self.evidence())['verdict'], 'WIN')
        d = scale_decision(*self.evidence(), item='k7b', chosen='L_grid', baseline='W_grid')
        self.assertEqual(d['verdict'], 'WIN')
        self.assertFalse(d['natural_contiguous_90s'])
        self.assertIn('no family-wise claim', d['multiplicity'])

    def test_no_target_superiority_is_null(self):
        args = self.evidence()
        for r in args[0].values(): r['ci95'] = [0., .2]
        self.assertEqual(self.decide(*args)['verdict'], 'NULL')

    def test_every_noninferiority_gate_is_required(self):
        for m, v in [('pq', -.051), ('visqol', -.021), ('mel_ssim', -.006), ('kl', .051), ('fad', .021)]:
            args = self.evidence(); r = args[2] if m == 'fad' else args[1][m]
            r['ci95'] = [0., v] if m in ['kl', 'fad'] else [v, 0.]
            self.assertEqual(self.decide(*args)['verdict'], 'NULL', m)

    def test_margin_boundaries_pass(self):
        args = self.evidence()
        for m, v in [('pq', -.05), ('visqol', -.02), ('mel_ssim', -.005)]: args[1][m]['ci95'] = [v, 0.]
        args[1]['kl']['ci95'] = [0., .05]; args[2]['ci95'] = [0., .02]
        self.assertEqual(self.decide(*args)['verdict'], 'WIN')

    def test_invalid_or_missing_evidence_is_inconclusive(self):
        for change in [dict(n=55), dict(ci95=[None, 0.]), dict(mean=float('nan')), dict(ci95=[1., 0.])]:
            args = self.evidence(); args[0]['pq'].update(change)
            self.assertEqual(self.decide(*args)['verdict'], 'INCONCLUSIVE')
        for change in [dict(draws=1000), dict(engine='approximation')]:
            args = self.evidence(); args[2].update(change)
            self.assertEqual(self.decide(*args)['verdict'], 'INCONCLUSIVE')

    def test_runtime_and_frozen_arm_required(self):
        args = self.evidence(); args[3]['complete'] = False
        self.assertEqual(self.decide(*args)['verdict'], 'INCONCLUSIVE')
        with self.assertRaises(AssertionError):
            scale_decision(*self.evidence(), item='k7b', chosen='L_grid', baseline='L10')

    def test_whole_embedding_float64_roundtrip(self):
        import numpy as np
        a = np.full((2, 3, 56, 512), 1./3., dtype='<f8')
        data = {k: {arm: a[i, j].tolist() for j, arm in enumerate(['C', 'candidate', 'baseline'])}
                for i, k in enumerate(['raw', 'aligned'])}
        digest = hashlib.sha256(json.dumps(data, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()
        packed = dict(encoding='float64-le-zlib-base64-lossless', shape=[2, 3, 56, 512],
            alignment_order=['raw', 'aligned'], arm_order=['C', 'candidate', 'baseline'],
            payload=base64.b64encode(zlib.compress(a.tobytes())).decode())
        self.assertEqual(decode_embeddings(packed, digest), data)
        packed['encoding'] = 'float32-le-zlib-base64-lossless'
        with self.assertRaises(AssertionError): decode_embeddings(packed, digest)

    def test_complete_bound_fad_merge(self):
        for row in merge_fad_shards(*self.merge_evidence()).values():
            self.assertEqual(row['ci95'], [-.1, -.1]); self.assertEqual(row['n'], 56)

    def test_incomplete_or_duplicate_draws_rejected(self):
        for duplicate in [False, True]:
            shards, e = self.merge_evidence()
            if duplicate: shards[0]['records'][1]['draw'] = 0
            else: shards[0]['records'].pop()
            with self.assertRaises(AssertionError): merge_fad_shards(shards, e)

    def test_wrong_source_binding_or_selection_leak_rejected(self):
        shards, e = self.merge_evidence(); shards[2]['source_ids'] = list(reversed(e['source_ids']))
        with self.assertRaises(AssertionError): merge_fad_shards(shards, e)
        shards, e = self.merge_evidence(); e['selection_source_ids'][0] = e['source_ids'][0]
        with self.assertRaises(AssertionError): merge_fad_shards(shards, e)

    def test_wrong_engine_or_digest_rejected(self):
        for key in ['engine', 'indices_sha256', 'contract_sha256', 'fad_helper_sha256', 'pilot_gate_sha256']:
            shards, e = self.merge_evidence(); shards[1][key] = 'changed'
            with self.assertRaises(AssertionError): merge_fad_shards(shards, e)

    def test_paired_fad_helper_uses_same_sources(self):
        import numpy as np
        from heldout_scale_contract import heldout_fad_shard
        clean = np.array([[0., 0.], [1., 0.], [0., 1.], [1., 1.]])
        group = dict(C=clean, baseline=clean, candidate=clean+np.array([.2, 0.]))
        result = heldout_fad_shard({k: deepcopy(group) for k in ['raw', 'aligned']}, 0, 12, draws=12)
        for r in result['records']:
            self.assertAlmostEqual(r['raw']['delta'], .04, places=7)
            self.assertEqual(r['raw'], r['aligned'])

    def test_scalar_to_final_raw_gate_end_to_end(self):
        from k7_scale_scalar_worker import main as scalar_main
        from k7_scale_finish_worker import main as finish_main
        from stitch_contract import windows, TARGETS
        origin = Path.cwd(); contract = (origin/'k7_scale_contract.py').read_text()
        ids = [str(i) for i in range(64)]
        cohort = dict(item='k7', source_ids=ids, pilot_source_ids=ids[:16],
            long_proxy_rows=[dict(source_id=s, id=s+'-'+str(j), official_split='train') for s in ids for j in range(3)])
        gate = dict(item='k7', status='COMPLETE_K7_PILOT_AGGREGATE', n_sources=16, source_ids=ids[:16],
            next_action='SCALE_TO_64', confirmatory_WIN=False,
            decision=dict(next_action='SCALE_TO_64', raw=True, confirmatory_WIN=False, selection_sources=ids[:8],
                confirmation_sources=ids[8:16], baseline='L10', chosen_on_selection='E10'))
        records = []
        for sid in ids:
            for arm in ['L10', 'E10']:
                for aligned in [False, True]:
                    for region in [r for r in windows() if r['region'] in {'whole', *TARGETS}]:
                        # Selection8 has an enormous raw benefit; confirm56 has none.
                        gain = 100. if sid in ids[:8] else (1. if aligned else 0.)
                        v = gain if arm == 'E10' else 0.
                        records.append(dict(region, source_id=sid, arm=arm, aligned=aligned,
                            pq=v, visqol=v, mel_ssim=0., kl=0., stereo_abs_error=0.))
        runtime = dict(rows=[dict(source_id=s, input_assembly_s=1., arms=dict(L10=2., E10=3.)) for s in ids],
            model_load_s_by_worker=[1., 1.], worker_wall_s_by_job=[1.], scope='synthetic')
        with tempfile.TemporaryDirectory() as temp:
            try:
                os.chdir(temp)
                Path('k7_scale_contract.py').write_text(contract)
                Path('scalar-payload.json').write_text(json.dumps(dict(records=records, runtime=runtime)))
                digest = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
                spec = dict(item='k7', cohort=cohort, pilot_gate=gate, cohort_sha256='cohort',
                    pilot_gate_sha256='gate', evaluator_binding='evaluator', payload_sha256=digest('scalar-payload.json'))
                scalar_main(spec)
                desc = json.loads(Path('k7-scale-scalars/result.json').read_text())
                self.assertEqual(desc['source_ids'], ids[8:])
                for src, dst in [('result.json', 'scalar-result.json'), ('primary-scalars.json', 'primary-scalars.json'),
                                 ('inference-runtime.json', 'inference-runtime.json')]:
                    Path(dst).write_text(Path('k7-scale-scalars', src).read_text())
                shards, expected = self.merge_evidence(); expected['contract_sha256'] = digest('k7_scale_contract.py')
                for s in shards:
                    p = s['part']; s['contract_sha256'] = expected['contract_sha256']
                    table = Path(f'fad-{p}-draws.jsonl')
                    table.write_text(''.join(json.dumps(r)+'\n' for r in s.pop('records')))
                    s.update(draw_table_sha256=digest(table), official_split='train', fresh_test_accessed=False, natural_contiguous_90s=False)
                    Path(f'fad-{p}-result.json').write_text(json.dumps(s))
                names = ['scalar-result.json', 'primary-scalars.json', 'inference-runtime.json']
                names += [f'fad-{p}-{suffix}' for p in range(10) for suffix in ['result.json', 'draws.jsonl']]
                finish_main(dict(expected=expected, payload_hashes={n: digest(n) for n in names}, provenance={}))
                result = json.loads(Path('k7-scale-finish/result.json').read_text())
                self.assertEqual(result['verdict'], 'NULL')
                self.assertEqual(result['aligned_sensitivity']['verdict'], 'WIN')
                self.assertEqual(result['primary_scalars']['raw']['blend_mean']['pq']['mean'], 0.)
            finally: os.chdir(origin)


if __name__ == '__main__': unittest.main()
