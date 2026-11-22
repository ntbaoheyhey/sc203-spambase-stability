"""Check fixed-strength and matched-PQ contrasts against a synthetic two-root E3 curve."""
import csv
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
with patch.object(sys, 'path', [str(ROOT / 'scripts/lanes/c2'), *sys.path]):
    import package_v34 as pkg


def synthetic_table():
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(['scope', 'source_id', 'arm', 'metric', 'n_variants', 'n_eligible', 'complete', 'value'])
    for scope, n, pairs_per_source in [('DEV_FIT32', 32, 7), ('FOCUS_union', 28, 5), ('vocal_panel', 17, 7)]:
        for sid in range(n):
            arms = [('IAD_SONIC_w%04d' % w, pq, w / 1000, 1 - w / 1000)
                    for w, pq in zip((0, 250, 500, 750, 1000), (6, 7, 8, 7, 6))]
            arms.append(('IAD_PLABELS_VSTEM_SONIC_w0500', 12 if scope == 'vocal_panel' else 7, .9, .9))
            for arm, pq, mel, snr in arms:
                for metric, value in [('pq', pq), ('mel_ssim', mel), ('mmsnr', snr), ('visqol', None)]:
                    complete = value is not None
                    writer.writerow([scope, str(sid), arm, metric, pairs_per_source if complete else 0,
                                     pairs_per_source, complete, value if complete else ''])
    return stream.getvalue()


class FrozenReferenceComparison(unittest.TestCase):
    def test_early_release_uses_measured_bypass_but_never_fills_positive_visqol_from_fast(self):
        header = 'scope,source_id,arm,metric,n_variants,n_eligible,complete,value\n'
        grids = {'no-prompt': ['A0', 'A1'], 'no-vocal': ['B0', 'B1']}
        early = header + 'FOCUS_union,s,A1,visqol,5,5,True,3.2\nFOCUS_union,s,B0,visqol,2,5,False,\n'
        fast = header + 'FOCUS_union,s,A1,pq,5,5,True,7.5\nFOCUS_union,s,B1,visqol,5,5,True,9\n'
        full = header + 'FOCUS_union,s,full0,visqol,5,5,True,3.0\nFOCUS_union,s,full1,visqol,5,5,True,4\n'
        joined = pkg.supplement_quality_sources(early, fast, full, grids, 'full0')
        values = {(r['arm'], r['metric']): r['value'] for r in csv.DictReader(io.StringIO(joined))}
        self.assertEqual(values, {('A1', 'visqol'): '3.2', ('A1', 'pq'): '7.5',
                                  ('A0', 'visqol'): '3.0', ('B0', 'visqol'): '3.0'})
        with self.assertRaisesRegex(ValueError, 'eligible variant counts'):
            pkg.supplement_quality_sources(early, fast.replace('5,5,True,7.5', '4,4,True,7.5'), full, grids, 'full0')

    @unittest.skipUnless(importlib.util.find_spec('numpy'), 'The numerical worker uses NumPy')
    def test_quality_profile_pairs_both_controls_and_keeps_missing_measurements_distinct(self):
        import numpy as np
        table = csv.DictReader(io.StringIO(synthetic_table()))
        buffers = {part: io.StringIO() for part in ('target', 'controls')}
        writers = {name: csv.DictWriter(buf, fieldnames=table.fieldnames) for name, buf in buffers.items()}
        for writer in writers.values():
            writer.writeheader()
        target = 'IAD_PLABELS_VSTEM_SONIC_w0500'
        families = ['IAD_PLABELS_VNULL_SONIC', 'IAD_PNULL_VSTEM_SONIC']
        for row in table:
            is_target = row['arm'] == target
            for arm in ([target] if is_target else [row['arm'].replace('IAD_SONIC', f) for f in families]):
                record = dict(row, arm=arm)
                w = int(arm.rsplit('_w', 1)[1]) / 1000
                writer = writers['target' if is_target else 'controls']
                if record['metric'] == 'pq':
                    target_kl = .0004
                    if is_target:
                        record['value'] = 12 if record['scope'] == 'vocal_panel' else 7.5
                        if record['scope'] == 'DEV_FIT32':
                            high_pq = int(record['source_id']) < 16
                            record['value'] = 9.5 if high_pq else 5.5
                            target_kl = .0015 if high_pq else .0003
                    elif record['scope'] == 'DEV_FIT32' and arm.startswith(families[1]):
                        record['value'] = float(record['value']) - 1
                    writer.writerow(dict(record, metric='kl', value=target_kl if is_target else .001 * w))
                    writer.writerow(dict(record, metric='lsd', value=2.5 if is_target else 2 + w))
                if record['metric'] == 'visqol' and (is_target or families[0] in arm):
                    record.update(value=2.55 if is_target else 2 + w, complete=True, n_variants=record['n_eligible'])
                if record['metric'] == 'visqol' and record['scope'] == 'DEV_FIT32':
                    if is_target:
                        record['value'] = 2.9
                    elif arm.startswith(families[1]):
                        record.update(value=2.875, complete=True, n_variants=record['n_eligible'])
                writer.writerow(record)
        pin, job = '7160e132b4', 'sc203-c3-quality-profile-fixture'
        fast_job = 'sc203-c3-fast-curves-fixture'
        pq_job = 'sc203-c3-joint-pq-fixture'
        early = io.StringIO()
        control_rows = csv.DictReader(io.StringIO(buffers['controls'].getvalue()))
        early_writer = csv.DictWriter(early, fieldnames=control_rows.fieldnames)
        early_writer.writeheader()
        early_writer.writerows(row for row in control_rows if row['metric'] == 'visqol')
        band_job = 'sc203-c3-separate-band-fixture'
        ref = families[0] + '_w0500'
        fad = ('scope,arm,reference,n_sources,n_pairs,seed,draws,status,mean,lo,hi\n'
               f'FOCUS_union,{target},{ref},28,140,20261120,10000,COMPLETE,.125,-.01,.15\n'
               f'FOCUS_union,{target},IAD_PLABELS_VSTEM_SONIC_w0000,28,140,20261120,10000,COMPLETE,.055,.01,.09\n'
               f'vocal_panel,{target},{ref},16,112,20261120,0,INSUFFICIENT_COMPLETE_SOURCES,,,\n')
        fad_k4 = f'scope,arm,reference,k4_status\nFOCUS_union,{target},{ref},MATCH\n'
        spectral = io.StringIO()
        spectral_row = dict(scope='FOCUS_union', arm=target, reference=families[1], metric='visqol',
                            unit='MOS-LQO', coverage='PARTIAL', status='SUPPORTED', k4_status='MATCH',
                            n_sources=2, n_pairs=10, source_ids='0 1', target_pq=7.2, delta=.1,
                            conditional_lo=-.05, conditional_hi=.2, draws=10000, supported_draws=7421,
                            missing_draws=2579, favorable_draws=5600, mean_crossings='[{"lo":0.2,"hi":0.2}]')
        spectral_writer = csv.DictWriter(spectral, fieldnames=spectral_row)
        spectral_writer.writeheader()
        spectral_writer.writerow(spectral_row)
        members = {f'pair{i}': str(max(0, i - 1)) for i in range(9)}
        band = {name: io.StringIO() for name in ('target', 'controls')}
        for role, stream in band.items():
            writer = csv.writer(stream)
            writer.writerow(['row_id','source_id','arm','pq','mel_ssim','mmsnr','visqol','kl','attr.xband.cosine_abs_error_after'])
            grid = [target] if role == 'target' else [f'{f}_w{w:04}' for f in families for w in (0,250,500,750,1000)]
            for arm in grid:
                w = int(arm.rsplit('_w', 1)[1]) / 1000
                is_target = arm == target
                quality = 3 if is_target else (2 if arm.startswith(families[0]) or w == .5 else '')
                for key, source_id in members.items():
                    writer.writerow([key, source_id, arm, 7.25 if is_target else 8 - 4 * abs(w - .5),
                                     2 if is_target else 1, 2 if is_target else 1, quality,
                                     .0004 if is_target else .001 * (1 - w), .3 if is_target else .2])
        git_output = subprocess.check_output
        def read_fixture(command, **kwargs):
            path = command[-1]
            if command[:2] == ['git', 'ls-tree'] and band_job in path:
                return path + '\n' if path.endswith('/round_two_xband_variants.csv') else ''
            if command[:2] == ['git', 'ls-tree'] and job in path:
                return path + '\n' if path.rsplit('/', 1)[1] in ('fad32.csv', 'frozen_ablation_fad_k4.csv', 'matched_lsd_visqol.csv', 'round_two_source_arm_metric.csv') else ''
            if command[:2] == ['git', 'show']:
                if path.endswith('/v34_r2_prompt_vocal_devfit32_full.json'):
                    request = json.loads(git_output(command, **kwargs))
                    request['items'] = [dict(source_id=s, row_id=k, split='DEV_FIT', types=['xband'], hidden_clipping=[False])
                                        for k,s in members.items()]
                    return json.dumps(request)
                if path.endswith('/round_two_xband_variants.csv'):
                    if pq_job in path:
                        return band['target'].getvalue() + band['controls'].getvalue().partition('\n')[2]
                    return band['controls' if band_job in path else 'target'].getvalue()
                if path.endswith('/round_two_source_arm_metric.csv'):
                    if pq_job in path:
                        return buffers['target'].getvalue() + buffers['controls'].getvalue().partition('\n')[2]
                    if band_job in path:
                        raise AssertionError('The variant-only release has no panel source table')
                    if job in path:
                        return early.getvalue()
                    return buffers['controls' if fast_job in path else 'target'].getvalue()
                if path.endswith('/fad32.csv'):
                    return fad
                if path.endswith('/frozen_ablation_fad_k4.csv'):
                    return fad_k4
                if path.endswith('/matched_lsd_visqol.csv'):
                    return spectral.getvalue()
            return git_output(command, **kwargs)
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as tmp:
            jobs = Path(tmp)
            args = SimpleNamespace(operating_release=(pin, job), job_id='c2-v34-quality-fixture',
                                   fast_release=(pin, fast_job), xband_release=(pin, band_job),
                                   account='hngnguynqucc', claim_id='H-C1/H-C2', timeout=600)
            band_args = SimpleNamespace(**{**vars(args), 'job_id':'c2-v34-band-only-fixture',
                                           'operating_release':(pin, band_job), 'xband_release':None, 'fast_release':None})
            support_args = SimpleNamespace(**{**vars(args), 'job_id':'c2-v34-pq-support-fixture',
                                              'task':'round2-pq-support', 'operating_release':(pin, pq_job),
                                              'xband_release':None, 'fast_release':None})
            guard = SimpleNamespace(c2_guard=lambda account, ref: None)
            with patch.object(pkg, 'JOBS', jobs), patch.dict(sys.modules, account_pool_c2=guard), \
                    patch.object(subprocess, 'check_output', side_effect=read_fixture):
                pkg.round2_reference(args, quality=True)
                pkg.round2_reference(band_args, quality=True, xband_only=True)
                pkg.round2_reference(support_args)
            support_folder = jobs / support_args.job_id
            subprocess.run([sys.executable, '-B', 'run.py'], cwd=support_folder, check=True)
            with (support_folder / 'round2-pq-support/pq_support.csv').open() as f:
                support = {r['scope']: r for r in csv.DictReader(f)}
            self.assertEqual(len(support), 4)
            expected_band = support['locked_single_xband']
            self.assertEqual(expected_band['both_pq_draws'], '10000')
            self.assertEqual(expected_band['no_prompt_multiple_component_draws'], '10000')
            self.assertEqual(json.loads(expected_band['no_prompt_point_w_intervals']), [[.3125,.3125],[.6875,.6875]])
            self.assertFalse(any('visqol' in k or 'quality' in k for k in expected_band))
            band_folder = jobs / band_args.job_id
            subprocess.run([sys.executable, '-B', 'run.py'], cwd=band_folder, check=True)
            band_out = band_folder / 'round2-quality'
            info = json.loads((band_out / 'result.json').read_text())
            self.assertEqual((info['panel_source_available'],info['n_sources'],info['n_pairs']), (False,8,9))
            with (band_out / 'joint_visqol.csv').open() as f:
                self.assertEqual([r['scope'] for r in csv.DictReader(f)], ['locked_single_xband'])
            with (band_out / 'xband_quality.csv').open() as f:
                band_rows = {(r['scope'],r['control'],r['metric'],r['comparison']):r for r in csv.DictReader(f)}
            self.assertEqual(band_rows['FOCUS_union','no-vocal','kl','matched_pq']['status'], 'INCOMPLETE_MEASUREMENTS')
            self.assertEqual(band_rows['locked_single_xband','no-vocal','kl','matched_pq']['paired_pairs'], '9')
            folder = jobs / args.job_id
            subprocess.run([sys.executable, '-B', 'run.py'], cwd=folder, check=True)
            info = json.loads((folder / 'round2-quality/result.json').read_text())
            self.assertTrue(info['panel_source_available'])
            self.assertTrue(info['control_release'][1].endswith('/' + job))
            self.assertTrue(info['fast_release'][1].endswith('/' + fast_job))
            self.assertTrue(info['xband_control_release'][1].endswith('/' + band_job))
            with (folder / 'round2-quality/off_quality.csv').open() as f:
                activation = {(r['scope'], r['system']):r for r in csv.DictReader(f)}
            activated = activation['FOCUS_union','no-vocal']
            self.assertEqual((activated['n_sources'], activated['visqol_up'], activated['up_preserved_pq']), ('28','28','28'))
            self.assertEqual(activated['fad_status'], 'NOT_RELEASED')
            null = activation['FOCUS_union','no-prompt']
            self.assertEqual((null['n_sources'], null['pq_sources'], null['up_lower_pq']), ('0','28',''))
            full = activation['FOCUS_union','prompt-vocal']
            self.assertEqual((full['status'], full['fad_status'], full['fad_delta']), ('MISSING','COMPLETE','0.055'))
            with (folder / 'round2-quality/panel_quality.csv').open() as f:
                rows = list(csv.DictReader(f))
            lookup = {(r['scope'], r['control'], r['comparison'], r['metric']): r for r in rows}
            self.assertEqual(len(lookup), 43)
            kl = lookup['FOCUS_union', 'no-vocal', 'matched_panel_pq', 'kl']
            self.assertAlmostEqual(float(kl['control_w']), .375)
            self.assertAlmostEqual(float(kl['delta']), .000025)
            self.assertEqual(kl['favorable_sources'], '0')
            self.assertAlmostEqual(float(kl['match_minus_fixed']), .000125)
            # The lower-KL control is the first root of PQ=6+4w. Recompute the
            # roots from the sampled songs and skip draws outside the fixture grid.
            all_songs = sorted(map(str, range(32)))
            target_pq = np.array([9.5 if int(s) < 16 else 5.5 for s in all_songs])
            samples = np.random.default_rng(20261120).integers(32, size=(10000, 32))
            draw_pq = target_pq[samples].mean(axis=1)
            supported = (draw_pq >= 6) & (draw_pq <= 8)
            expected = .001 * (.5 - (draw_pq[supported] - 6) / 4)
            dev = lookup['DEV_FIT32','no-vocal','matched_panel_pq','kl']
            self.assertGreater(int(dev['missing_crossings']), 0)
            self.assertEqual(int(dev['supported_draws']), int(supported.sum()))
            np.testing.assert_allclose([float(dev['match_minus_fixed_lo']), float(dev['match_minus_fixed_hi'])],
                                       np.quantile(expected, [.025,.975]), atol=1e-12)
            # The other grid ends at PQ 7. Its mean misses the target, but some
            # source draws still have an identified adjustment.
            low_grid = lookup['DEV_FIT32','no-prompt','matched_panel_pq','kl']
            supported = (draw_pq >= 5) & (draw_pq <= 7)
            expected = .001 * (.5 - (draw_pq[supported] - 5) / 4)
            self.assertEqual((low_grid['status'], low_grid['delta'], low_grid['match_minus_fixed']),
                             ('NO_PANEL_PQ_CROSSING', '', ''))
            self.assertEqual(int(low_grid['supported_draws']), int(supported.sum()))
            np.testing.assert_allclose([float(low_grid['match_minus_fixed_lo']), float(low_grid['match_minus_fixed_hi'])],
                                       np.quantile(expected, [.025,.975]), atol=1e-12)
            vis = lookup['FOCUS_union', 'no-vocal', 'matched_panel_pq', 'visqol']
            self.assertAlmostEqual(float(vis['control_w']), .625)
            self.assertAlmostEqual(float(vis['delta']), -.075)
            self.assertAlmostEqual(float(vis['match_minus_fixed']), -.125)
            with (folder / 'round2-quality/joint_visqol.csv').open() as f:
                joint_quality = {r['scope']: r for r in csv.DictReader(f)}
            shared = joint_quality['DEV_FIT32']
            no_prompt_hits = (draw_pq >= 5) & (draw_pq <= 7)
            no_vocal_hits = (draw_pq >= 6) & (draw_pq <= 8)
            common = no_prompt_hits & no_vocal_hits
            self.assertEqual((shared['status'], shared['delta_visqol']), ('NO_JOINT_PANEL_PQ_CROSSING',''))
            self.assertEqual([int(shared[k]) for k in ('both_pq_draws','only_no_prompt','only_no_vocal','neither')],
                             [common.sum(), (no_prompt_hits & ~no_vocal_hits).sum(),
                              (~no_prompt_hits & no_vocal_hits).sum(), (~(no_prompt_hits | no_vocal_hits)).sum()])
            joint_gaps = 2.9 - np.maximum(2.875, 2 + (10 - draw_pq[common]) / 4)
            self.assertEqual(int(shared['wins_against_both']), int((joint_gaps > 0).sum()))
            np.testing.assert_allclose([float(shared['conditional_lo']), float(shared['conditional_hi'])],
                                       np.quantile(joint_gaps, [.025,.975]), atol=1e-12)
            focus_shared = joint_quality['FOCUS_union']
            self.assertEqual((focus_shared['status'], focus_shared['both_pq_draws'], focus_shared['quality_draws'],
                              focus_shared['wins_against_both']), ('INCOMPLETE_VISQOL_GRID','10000','0',''))
            band_shared = joint_quality['locked_single_xband']
            self.assertEqual((band_shared['n_sources'], band_shared['n_pairs'], band_shared['target_pq']),
                             ('8','9','7.25'))
            missing = lookup['FOCUS_union', 'no-prompt', 'matched_panel_pq', 'visqol']
            self.assertEqual((missing['n_sources'], missing['draws'], missing['missing_crossings'], missing['delta']), ('0','0','',''))
            self.assertEqual(missing['k4_status'], '')
            self.assertEqual(missing['match_minus_fixed_lo'], '')
            subset = lookup['FOCUS_union','no-prompt','matched_available_sources_pq','visqol']
            self.assertEqual((subset['n_sources'], subset['n_pairs'], subset['source_ids']), ('2','10','0 1'))
            self.assertEqual((subset['target_sources'], subset['target_pairs']), ('28','140'))
            self.assertEqual((subset['delta'], subset['lo'], subset['hi']), ('0.1','-0.05','0.2'))
            self.assertEqual((subset['target_panel_pq'], subset['supported_draws'], subset['missing_crossings']),
                             ('7.2','7421','2579'))
            self.assertEqual((subset['k4_status'], subset['mean_crossings']), ('MATCH', spectral_row['mean_crossings']))
            self.assertEqual((subset['favorable_sources'], subset['control_w']), ('',''))
            self.assertEqual(subset['match_minus_fixed'], '')
            outside = lookup['vocal_panel', 'no-vocal', 'matched_panel_pq', 'kl']
            self.assertEqual((outside['status'], outside['missing_crossings'], outside['delta']), ('NO_PANEL_PQ_CROSSING','10000',''))
            self.assertEqual((outside['match_minus_fixed'], outside['match_minus_fixed_lo']), ('',''))
            measured = lookup['FOCUS_union', 'no-vocal', 'same_w', 'fad_clap']
            self.assertEqual((float(measured['delta']), float(measured['lo']), float(measured['hi']), measured['k4_status']),
                             (.125, -.01, .15, 'MATCH'))
            self.assertEqual(lookup['vocal_panel','no-vocal','same_w','fad_clap']['n_sources'], '16')
            self.assertEqual(lookup['FOCUS_union','no-prompt','same_w','fad_clap']['status'], 'NOT_RELEASED')
            self.assertFalse(any(r['comparison'] != 'same_w' for r in rows if r['metric'] == 'fad_clap'))
            with (folder / 'round2-quality/xband_quality.csv').open() as f:
                bands = {(r['scope'], r['control'], r['comparison'], r['metric']): r for r in csv.DictReader(f)}
            self.assertEqual(len(bands), 16)
            part = bands['FOCUS_union','no-vocal','matched_pq','kl']
            separate = bands['locked_single_xband','no-vocal','matched_pq','kl']
            self.assertAlmostEqual(float(part['control_w']), .375)
            self.assertAlmostEqual(float(part['xband_weight']), 9/140)
            self.assertAlmostEqual(float(part['xband_contribution']), (.0004 - .000625) * 9 / 140)
            self.assertAlmostEqual(float(part['remaining_contribution']) + float(part['xband_contribution']), float(kl['delta']))
            self.assertAlmostEqual(float(separate['control_w']), .6875)
            self.assertAlmostEqual(float(separate['panel_gap']), .0000875)
            self.assertEqual(separate['xband_contribution'], '')
            self.assertEqual(bands['locked_single_xband','no-prompt','same_w','visqol']['paired_sources'], '8')
            self.assertEqual(bands['locked_single_xband','no-prompt','matched_pq','visqol']['status'], 'INCOMPLETE_MEASUREMENTS')
            with (folder / 'round2-quality/xband_joint.csv').open() as f:
                joint = {(r['control'], r['comparison']): r for r in csv.DictReader(f)}
            self.assertEqual(joint['no-vocal','matched_pq']['all_three_fidelities_higher_and_error_higher_draws'], '10000')
            self.assertEqual(joint['no-prompt','same_w']['all_three_fidelities_higher_draws'], '10000')
            self.assertEqual(joint['no-prompt','matched_pq']['all_three_fidelities_higher_draws'], '')

    def test_w0_stem_reuse_requires_the_identical_registered_waveform_and_separator(self):
        off = 'IAD_PNULL_VSTEM_SONIC_w0000'
        control = dict(sha256='control-wav', pcm_float32_sha256='samples')
        item = dict(row_id='r', source_id='song', arms={'C': {'sha256': 'clean'}, off: control},
                    paired_correct_x={off: dict(sha256='e3-wav', pcm_float32_sha256='samples')})
        plan = dict(reuse_existing_scores=True, per_strength={off: pkg.E3_OFF_ARM})
        request = dict(items=[item], requested_comparisons={'reference': plan})
        row = dict(row_id='r', source_id='song', arm=pkg.E3_OFF_ARM, model='htdemucs',
                   clean_sha='clean', arm_sha='e3-wav', recipe='separator', distance=.4)
        anchors = {('r', 'htdemucs', 'clean', 'separator')}

        def reuse(*rows, direct=()):
            return pkg.reuse_w0_stems(request, off, rows, set(direct), anchors)

        aliases, conflicts = reuse(row, row)
        self.assertEqual(conflicts, 0)
        alias, = aliases
        self.assertEqual((alias['arm'], alias['arm_sha'], alias['measured_arm'], alias['measured_arm_sha'],
                          alias['distance']), (off, 'control-wav', pkg.E3_OFF_ARM, 'e3-wav', .4))
        for field, value in [('arm', 'IAD_SONIC_w0250'), ('clean_sha', 'other-clean'), ('arm_sha', 'other-wav'),
                             ('source_id', 'different-song'), ('row_id', 'other-variant'), ('recipe', 'other-recipe'),
                             ('model', 'scnet_small'), ('distance', float('nan')), ('distance', None)]:
            with self.subTest(field=field, value=value):
                self.assertEqual(reuse(dict(row, **{field: value})), ([], 0))
        self.assertEqual(reuse(row, direct=[('r', off, 'htdemucs')]), ([], 0))
        self.assertEqual(reuse(row, dict(row, distance=.8), row), ([], 1))
        plan['reuse_existing_scores'] = False
        self.assertEqual(reuse(row), ([], 0))
        plan['reuse_existing_scores'] = True
        plan['per_strength'][off] = 'IAD_SONIC_w0250'
        self.assertEqual(reuse(row), ([], 0))
        plan['per_strength'][off] = pkg.E3_OFF_ARM
        control['pcm_float32_sha256'] = 'different-samples'
        self.assertEqual(reuse(row), ([], 0))

    @unittest.skipUnless(importlib.util.find_spec('numpy'), 'The numerical worker uses NumPy')
    def test_offline_stem_package_accepts_separate_pq_and_distance_releases(self):
        request = pkg.read_json(pkg.OUT / 'requests/v34_r2_prompt_vocal_devfit32_full.json')
        plan = request['requested_comparisons']['round2_ablation']
        target, grid = plan['target_grid'][2], plan['controls']['H-C2']
        vocal = [r for r in request['items'] if r['vocal_label'] == 'vocal']
        ids = sorted({r['source_id'] for r in vocal})[:3]
        pq, stems = {}, {}
        for part, arms in [('target', ['S', target]), ('control', grid)]:
            stream = io.StringIO()
            writer = csv.writer(stream)
            writer.writerow(['scope','source_id','arm','metric','n_variants','n_eligible','complete','value'])
            distances = []
            for index, sid in enumerate(ids):
                for j, arm in enumerate(arms):
                    quality = (0 if arm == 'S' else .5 + index) if part == 'target' else j / 4
                    for scope in ('DEV_FIT32', 'vocal_panel'):
                        writer.writerow([scope, sid, arm, 'pq', 7, 7, True, quality])
                    for item in (r for r in vocal if r['source_id'] == sid):
                        for model in ('htdemucs', 'scnet_small', 'melband_kj'):
                            if part == 'control' and index == 0 and arm == grid[0] and model != 'htdemucs':
                                continue
                            if index == 2 and arm == grid[-1] and model == 'melband_kj':
                                continue
                            d = (4 if arm == 'S' else 2) if part == 'target' else 3 + j / 4
                            record = dict(row_id=item['row_id'], source_id=sid, model=model, arm=arm,
                                          clean_sha=item['arms']['C']['sha256'], recipe='fixture',
                                          distance=d, floor=1 if arm=='S' else None)
                            distances.append(json.dumps(record))
                            if arm == 'S':
                                e3 = item['paired_correct_x'][plan['target_grid'][0]]
                                off_distance = 3 if index == 0 and model != 'htdemucs' else 9
                                distances.append(json.dumps(dict(record, arm=pkg.E3_OFF_ARM, arm_sha=e3['sha256'],
                                                                 distance=off_distance, floor=None)))
            pq[part], stems[part] = stream.getvalue(), '\n'.join(distances)
        pin = '2c3ad082ea8d3a8c28e7e04d56604cad3c6553c4'
        control_job = 'sc203-c3-stem-control-fixture'
        target_job = 'sc203-c3-stem-target-fixture'
        e3_job = 'sc203-c3-stem-e3-fixture'
        joint_job = 'sc203-c3-stem-joint-fixture'
        label_arms = dict(zip(grid, plan['controls']['H-C1']))
        joint_pq = io.StringIO()
        reader = csv.DictReader(io.StringIO(pq['control']))
        writer = csv.DictWriter(joint_pq, fieldnames=reader.fieldnames, lineterminator='\n')
        writer.writeheader()
        for row in reader:
            writer.writerow(row)
            writer.writerow(dict(row, arm=label_arms[row['arm']], value=float(row['value']) + 1))
        label_distances = [json.dumps(dict(row, arm=label_arms[row['arm']]))
                           for row in map(json.loads, stems['control'].splitlines())]
        git_output = subprocess.check_output

        control_blob = 'e' * 40

        def read_fixture(command, **options):
            if command == ['git', 'cat-file', 'blob', control_blob]:
                return stems['control']
            if command[:2] == ['git', 'show']:
                key = command[2]
                part = 'control' if control_job in key else 'target'
                if key.endswith(':scripts/lanes/c2/compare_vocal_matched_pq.py'):
                    return (pkg.SCRIPTS / 'compare_vocal_matched_pq.py').read_text()
                if joint_job in key:
                    if key.endswith('/round_two_source_arm_metric.csv'):
                        return joint_pq.getvalue()
                    if key.endswith('/distances.jsonl'):
                        return '\n'.join([stems['control'], *label_distances])
                if e3_job in key:
                    if key.endswith('/round_two_source_arm_metric.csv'):
                        return pq['control'].replace('IAD_PLABELS_VNULL_SONIC_w', 'IAD_SONIC_w')
                    if key.endswith('/distances.jsonl'):
                        positive = [line.replace('IAD_PLABELS_VNULL_SONIC_w', 'IAD_SONIC_w')
                                    for line in stems['control'].splitlines() if json.loads(line)['arm'] != grid[0]]
                        return '\n'.join([stems['target'], *positive])
                if key.endswith('/round_two_source_arm_metric.csv'):
                    return pq[part]
                if key.endswith('sc203-c3-stem-fixed-only-fixture/distances.jsonl'):
                    return '\n'.join(s for s in stems['control'].splitlines() if json.loads(s)['arm'] == grid[2])
                if key.endswith('sc203-c3-stem-conflict-fixture/distances.jsonl'):
                    records = map(json.loads, stems['target'].splitlines())
                    conflict = next(r for r in records if r['arm'] == pkg.E3_OFF_ARM and r['source_id'] == ids[0]
                                    and r['model'] == 'scnet_small')
                    return json.dumps(dict(conflict, distance=8))
                if key.endswith('/distances.jsonl'):
                    return stems[part]
            return git_output(command, **options)

        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as tmp:
            jobs = Path(tmp)
            args = SimpleNamespace(operating_release=(pin, control_job), job_id='c2-v34-stem-fixture',
                                   account='vientaifjs', claim_id='H-C2', timeout=600)
            guard = SimpleNamespace(c2_guard=lambda account, ref: None)
            with patch.object(pkg, 'JOBS', jobs), patch.dict(sys.modules, account_pool_c2=guard), \
                    patch.object(subprocess, 'check_output', side_effect=read_fixture):
                with self.assertRaisesRegex(ValueError, 'No shared vocal source'):
                    pkg.round2_reference(args, control='no-vocal', stem_releases=[(pin, target_job)])
                pkg.round2_reference(args, control='no-vocal',
                                     stem_releases=[(pin, target_job), ('blob:' + control_blob, control_job)])
                args.job_id = 'c2-v34-stem-fixed-only-fixture'
                pkg.round2_reference(args, control='no-vocal',
                                     stem_releases=[(pin, target_job), (pin, 'sc203-c3-stem-fixed-only-fixture')])
                args.job_id = 'c2-v34-stem-conflict-fixture'
                pkg.round2_reference(args, control='no-vocal', stem_releases=[
                    (pin, control_job), (pin, 'sc203-c3-stem-conflict-fixture'), (pin, target_job)])
                args.job_id, args.operating_release = 'c2-v34-stem-e3-fixture', (pin, e3_job)
                pkg.round2_reference(args, control='e3', stem_releases=[(pin, e3_job)])
                args.job_id, args.operating_release = 'c2-v34-stem-joint-fixture', (pin, joint_job)
                pkg.round2_reference(args, control='both', stem_releases=[(pin, target_job), (pin, joint_job)])
            folder = jobs / 'c2-v34-stem-fixture'
            meta = pkg.read_json(folder / 'kernel-metadata.json')
            self.assertTrue(meta['is_private'])
            self.assertFalse(meta['enable_gpu'] or meta['enable_internet'] or meta['kernel_sources'] or meta['dataset_sources'])
            subprocess.run([sys.executable, '-B', 'run.py'], cwd=folder, check=True)
            result = pkg.read_json(folder / 'round2-stem/result.json')
            self.assertEqual(result['stem_releases'][1], ['blob:' + control_blob, pkg.c3_score_directory(control_job)])
            self.assertEqual((result['n_sources'], result['n_pairs'], result['eligible_sources'], result['eligible_pairs']),
                             (3, 21, 17, 119))
            self.assertEqual(result['matched_grid_sources'], 2)
            self.assertEqual((result['w0_reuse']['distances'], result['w0_reuse']['variants']), (14, 7))
            self.assertEqual(result['coverage']['same_w_on_matched_sources']['n_pairs'], 14)
            self.assertEqual((result['draws'], result['selected_w'], result['control']), (10000, .5, 'no-vocal'))
            self.assertTrue(all(v == .5 for v in result['recovery_gain']['same_w'].values()))
            self.assertTrue(all(abs(v-2/3) < 1e-12 for v in result['recovery_gain']['matched_pq'].values()))
            with (folder / 'round2-stem/paired_stems.csv').open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 9)
            self.assertTrue(all(r['reference'] == 'H-C2' for r in rows))
            folder = jobs / 'c2-v34-stem-fixed-only-fixture'
            subprocess.run([sys.executable, '-B', 'run.py'], cwd=folder, check=True)
            partial = pkg.read_json(folder / 'round2-stem/result.json')
            self.assertEqual((partial['n_sources'], partial['matched_grid_sources']), (3, 0))
            self.assertEqual(partial['w0_reuse']['distances'], 63)
            self.assertEqual(set(partial['recovery_gain']), {'same_w'})
            folder = jobs / 'c2-v34-stem-conflict-fixture'
            subprocess.run([sys.executable, '-B', 'run.py'], cwd=folder, check=True)
            conflict = pkg.read_json(folder / 'round2-stem/result.json')
            self.assertEqual((conflict['n_sources'], conflict['matched_grid_sources']), (3, 1))
            self.assertEqual((conflict['w0_reuse']['distances'], conflict['w0_reuse']['ambiguous_distances']), (13, 1))
            folder = jobs / 'c2-v34-stem-e3-fixture'
            subprocess.run([sys.executable, '-B', 'run.py'], cwd=folder, check=True)
            e3 = pkg.read_json(folder / 'round2-stem/result.json')
            self.assertEqual((e3['control'], e3['n_sources'], e3['matched_grid_sources']), ('e3', 3, 2))
            self.assertEqual(e3['w0_reuse']['distances'], 0)
            with (folder / 'round2-stem/paired_stems.csv').open() as f:
                e3_rows = list(csv.DictReader(f))
            self.assertEqual({r['reference'] for r in e3_rows}, {'E3'})
            self.assertEqual({r['comparison'] for r in e3_rows}, {'same_w', 'same_w_on_matched_sources', 'matched_pq'})
            folder = jobs / 'c2-v34-stem-joint-fixture'
            subprocess.run([sys.executable, '-B', 'run.py'], cwd=folder, check=True)
            joint = pkg.read_json(folder / 'round2-stem/result.json')
            self.assertEqual((joint['fixed_sources'], joint['matched_grid_sources'], joint['n_pairs']), (3, 2, 14))
            self.assertGreater(joint['draws_first_only'], 0)
            self.assertGreater(joint['draws_second_only'], 0)
            self.assertEqual(joint['draws_neither'], 0)
            self.assertEqual(joint['draws'], joint['draws_both'] + joint['draws_first_only'] + joint['draws_second_only'])
            self.assertEqual(joint['all_three_closer_draws'], joint['supported_draws'])
            self.assertTrue(all(abs(value - 1/3) < 1e-12 for value in joint['recovery_gain'].values()))

    @unittest.skipUnless(importlib.util.find_spec('numpy'), 'The numerical worker uses NumPy')
    def test_packaged_job_keeps_pairing_roots_and_missing_support(self):
        pin = '2c3ad082ea8d3a8c28e7e04d56604cad3c6553c4'
        job = 'sc203-c3-synthetic'
        key = pin + ':outputs/lanes/c3/devfit32_v34/' + job + '/round_two_source_arm_metric.csv'
        git_output = subprocess.check_output

        def read_with_fixture(command, **options):
            if command == ['git', 'show', key]:
                return synthetic_table()
            return git_output(command, **options)

        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
            jobs = Path(tmp)
            args = SimpleNamespace(operating_release=(pin, job), job_id='c2-v34-reference-fixture',
                                   account='vientaifjs', claim_id='H-C1', timeout=600)
            guard = SimpleNamespace(c2_guard=lambda account, ref: None)
            with patch.object(pkg, 'JOBS', jobs), patch.dict(sys.modules, account_pool_c2=guard), \
                    patch.object(subprocess, 'check_output', side_effect=read_with_fixture):
                pkg.round2_reference(args)
            folder = jobs / args.job_id
            meta = pkg.read_json(folder / 'kernel-metadata.json')
            self.assertTrue(meta['is_private'])
            self.assertFalse(meta['enable_gpu'] or meta['enable_internet'] or meta['kernel_sources'])
            subprocess.run([sys.executable, '-B', 'run.py'], cwd=folder, check=True)
            result = json.loads((folder / 'round2-e3-reference/result.json').read_text())
            self.assertEqual(result['freeze_commit'], pkg.C2_ROUND2_FREEZE)
            focus = result['panels']['FOCUS_union']
            frozen, same = (focus['direct'][key]['metrics'] for key in ('frozen_e3', 'same_w_e3'))
            self.assertAlmostEqual(frozen['mel_ssim']['delta'], .65)
            self.assertAlmostEqual(same['mel_ssim']['lo'], .4)
            self.assertEqual(same['pq']['delta'], -1.)
            self.assertEqual(same['visqol']['status'], 'INCOMPLETE')
            self.assertEqual(focus['matched_e3']['mean_crossings_e3_w'], [[.25, .25], [.75, .75]])
            self.assertEqual(focus['matched_e3']['joint_fidelity_wins'], 10000)
            for metric in ('mel_ssim', 'mmsnr'):
                self.assertAlmostEqual(focus['matched_e3'][metric]['delta'], .15)
                self.assertAlmostEqual(focus['matched_e3'][metric]['conditional_hi'], .15)
            missing = result['panels']['vocal_panel']['matched_e3']
            self.assertEqual((missing['supported_draws'], missing['missing_crossings']), (0, 10000))
            self.assertIsNone(missing['mmsnr']['delta'])
            self.assertIsNone(missing['mmsnr']['conditional_lo'])

    @unittest.skipUnless(importlib.util.find_spec('numpy'), 'The numerical worker uses NumPy')
    def test_source_pairs_use_the_panel_roots_and_a_separately_released_control(self):
        reader = csv.DictReader(io.StringIO(synthetic_table()))
        streams = {kind: io.StringIO() for kind in ('target', 'control')}
        writers = {k: csv.DictWriter(stream, fieldnames=reader.fieldnames) for k, stream in streams.items()}
        for writer in writers.values():
            writer.writeheader()
        for row in reader:
            if row['arm'].startswith('IAD_SONIC_'):
                if (row['scope'], row['source_id'], row['arm'], row['metric']) == (
                        'DEV_FIT32', '3', 'IAD_SONIC_w0500', 'mmsnr'):
                    row.update(value='', n_variants=6, complete=False)
                row['arm'] = row['arm'].replace('IAD_SONIC', 'IAD_PLABELS_VNULL_SONIC')
                strength = int(row['arm'].rsplit('_w', 1)[1]) / 1000
                if row['metric'] == 'pq':
                    writers['control'].writerow(dict(row, metric='lsd', value=2 + strength))
                if row['metric'] == 'visqol' and not (
                        row['scope'] == 'DEV_FIT32' and row['source_id'] == '3' and strength == 1):
                    row.update(value=3 + strength, n_variants=row['n_eligible'], complete=True)
                writers['control'].writerow(row)
            else:
                if row['source_id'] == '0' and row['metric'] in ('mel_ssim', 'mmsnr'):
                    row['value'] = '.1'
                if row['metric'] == 'pq':
                    writers['target'].writerow(dict(row, metric='lsd', value=1.5 + .5 * (int(row['source_id']) % 2)))
                if row['metric'] == 'visqol':
                    # ViSQOL for the frozen candidate arrived alongside the later ablation scores.
                    writers['control'].writerow(dict(row, value=3.8, complete=True, n_variants=row['n_eligible']))
                writers['target'].writerow(row)

        pin = '2c3ad082ea8d3a8c28e7e04d56604cad3c6553c4'
        job = 'sc203-c3-no-vocal-fixture'
        git_output = subprocess.check_output

        def read_fixture(command, **options):
            if command[:2] == ['git', 'show'] and command[2].endswith('/round_two_source_arm_metric.csv'):
                return streams['control' if job in command[2] else 'target'].getvalue()
            return git_output(command, **options)

        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as tmp:
            jobs = Path(tmp)
            args = SimpleNamespace(operating_release=(pin, job), job_id='c2-v34-source-pair-fixture',
                                   account='vientaifjs', claim_id='H-C2', timeout=600)
            guard = SimpleNamespace(c2_guard=lambda account, ref: None)
            with patch.object(pkg, 'JOBS', jobs), patch.dict(sys.modules, account_pool_c2=guard), \
                    patch.object(subprocess, 'check_output', side_effect=read_fixture):
                with self.assertRaisesRegex(ValueError, 'no-prompt score release lacks'):
                    pkg.round2_reference(args, control='no-prompt')
                pkg.round2_reference(args, control='no-vocal')
            folder = jobs / args.job_id
            subprocess.run([sys.executable, '-B', 'run.py'], cwd=folder, check=True)
            output = folder / 'round2-source-pairs'
            result = json.loads((output / 'result.json').read_text())
            self.assertEqual(result['control'], 'no-vocal')
            self.assertEqual(result['focus_both_higher_sources'], {'same_w': 27, 'matched_panel_pq': 27})
            partial = result['panels']['DEV_FIT32']
            self.assertEqual((result['n_sources'], result['n_pairs']), (31, 217))
            self.assertEqual(partial['same_w']['mmsnr']['status'], 'INCOMPLETE')
            self.assertIsNone(partial['same_w']['mmsnr']['delta'])
            self.assertEqual(partial['matched_panel_pq']['status'], 'INCOMPLETE_CONTROL_GRID')
            self.assertEqual(partial['matched_panel_pq']['complete_grid_sources'], 31)
            self.assertEqual(partial['matched_panel_pq']['lsd']['status'], 'COMPLETE')
            self.assertEqual(partial['matched_panel_pq']['visqol']['complete_grid_sources'], 31)
            focus = result['panels']['FOCUS_union']
            self.assertEqual(focus['target_sources_supplemented'], {'lsd': 0, 'visqol': 28})
            self.assertAlmostEqual(focus['same_w']['lsd']['delta'], -.75)
            lsd = focus['matched_panel_pq']['lsd']
            self.assertAlmostEqual(lsd['delta'], -.5)
            self.assertLess(lsd['conditional_lo'], lsd['delta'])
            self.assertLess(lsd['delta'], lsd['conditional_hi'])
            self.assertEqual((lsd['favorable_sources'], lsd['favorable_draws']), (28, 10000))
            self.assertAlmostEqual(focus['matched_panel_pq']['visqol']['conditional_hi'], .05)
            missing = result['panels']['vocal_panel']['matched_panel_pq']
            self.assertEqual((missing['supported_draws'], missing['evaluated_sources']), (0, 0))
            self.assertIsNone(missing['both_higher_sources'])
            self.assertIsNone(missing['lsd']['favorable_sources'])
            with (output / 'paired_sources.csv').open() as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows), 2 * (32 + 28 + 17))
            first = next(r for r in rows if (r['scope'], r['comparison'], r['source_id']) ==
                         ('FOCUS_union', 'matched_panel_pq', '0'))
            self.assertEqual((first['control_w_mel_ssim'], first['control_w_mmsnr']), ('0.75', '0.25'))
            self.assertAlmostEqual(float(first['delta_mel_ssim']), -.65)
            self.assertAlmostEqual(float(first['delta_mmsnr']), -.65)
            self.assertEqual((first['control_w_lsd'], first['control_w_visqol']), ('0.25', '0.75'))
            self.assertAlmostEqual(float(first['delta_lsd']), -.75)
            self.assertAlmostEqual(float(first['delta_visqol']), .05)
            self.assertTrue(all(r['delta_mel_ssim'] == r['delta_mmsnr'] == '' for r in rows
                                if r['scope'] == 'vocal_panel' and r['comparison'] == 'matched_panel_pq'))
