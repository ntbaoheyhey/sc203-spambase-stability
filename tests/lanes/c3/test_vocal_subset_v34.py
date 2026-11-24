import csv
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from src.lanes.c3.vocal_panel_v34 import main, summarize, summarize_controls
from src.lanes.c3.scalar_k4_v34 import check_oracle_vocal, check_vocal_recovery


class VocalSubset(unittest.TestCase):
    def test_round_two_pairs_each_delivered_strength_with_its_e3_reference(self):
        candidate = 'IAD_PLABELS_VSTEM_SONIC_w'
        e3 = 'IAD_SONIC_w'
        no_prompt, no_vocal = 'IAD_PNULL_VSTEM_SONIC_w0250', 'IAD_PLABELS_VNULL_SONIC_w0250'
        values = {'S': 5., no_prompt:3., no_vocal:3., e3+'0000': 4., candidate+'0000': 4.,
                  e3+'0250': 3., candidate+'0250': 2., candidate+'1000': 1.}
        rows, records = [], []
        for sid in ('A', 'B'):
            for variant in range(7):
                key = f'{sid}-{variant}'
                rows.append(dict(row_id=key, source_id=sid, arms=values))
                for arm, value in values.items():
                    records.append(dict(row_id=key, source_id=sid, model='fixture',
                                        arm=arm, distance=value, floor=1.))
        with TemporaryDirectory() as tmp:
            summarize_controls(records, ['fixture'], rows, Path(tmp))
            with (Path(tmp)/'vocal_paired.csv').open() as stream:
                results = {(r['arm'], r['reference_arm'], r['metric']): r for r in csv.DictReader(stream)}
        expected = {(candidate+w, e3+w, metric) for w in ('0000','0250')
                    for metric in ('distance_delta','recovery_delta')}
        expected.update((candidate+'0250', control, metric) for control in (no_prompt,no_vocal)
                        for metric in ('distance_delta','recovery_delta'))
        self.assertEqual(set(results), expected)
        for (arm, _, metric), row in results.items():
            self.assertEqual((row['n_sources'], row['n_pairs'], row['draws']), ('2','14','10000'))
            value = 0. if arm.endswith('0000') else (-1. if metric == 'distance_delta' else .25)
            for field in ('mean','lo','hi'):
                self.assertAlmostEqual(float(row[field]), value)

    def test_practical_k4_uses_all_seventeen_sources_and_the_s_floor(self):
        arm = 'IAD_SONIC_w0250'
        model = 'synthetic'
        items, records, panel = {}, [], []
        for source in range(17):
            for variant in range(7):
                sid, key = str(source), f'{source}-{variant}'
                pins = {'C':'clean-'+sid, 'S':'s-'+key, arm:'e3-'+key}
                items[key] = dict(source_id=sid,pins=pins)
                panel.append(dict(row_id=key,source_id=sid,arms=pins))
                floor, excess = .5 + variant/50, 1. + source/10
                for name, distance in [('S',floor+excess),(arm,floor+.75*excess)]:
                    records.append(dict(row_id=key,source_id=sid,arm=name,model=model,
                                        clean_sha=pins['C'],arm_sha=pins[name],distance=distance,
                                        floor=floor,recipe='fixture'))
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            measured=root/'example/vocal_panel'
            measured.mkdir(parents=True)
            (measured/'distances.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in records))
            summarize(records,[model],measured,panel)
            check_vocal_recovery(dict(practical_vocal='owner/example',items=items,models=[model]),root,root)
            with (root/'practical_vocal_k4.csv').open() as f:
                row,=csv.DictReader(f)
        self.assertEqual((row['status'],row['n_sources'],row['n_pairs'],row['raw_distance_rows']),
                         ('MATCH','17','119','238'))
        for k in ('recovery','recovery_lo','recovery_hi'):
            self.assertAlmostEqual(float(row[k]),.25)

    def test_oracle_k4_resamples_numerator_and_denominator_together(self):
        ref, arm = 'C_ORACLE_ROUNDTRIP','IAD_ORACLE_w1000'
        models = ['first','second','third']
        items, records = {}, []
        for sid,base,candidate in [('A',3.,2.5),('B',7.,4.)]:
            for j in range(7):
                k = sid+str(j)
                pins = {'C':'clean'+sid,ref:'ref'+k,arm:'arm'+k}
                items[k] = dict(source_id=sid,pins=pins)
                for model in models:
                    for a,d in ((ref,base),(arm,candidate)):
                        records.append(dict(row_id=k,arm=a,model=model,source_id=sid,clean_sha=pins['C'],
                                            arm_sha=pins[a],distance=d,floor=1.,recipe='synthetic'))
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            panel = root/'example'/'vocal_panel'
            panel.mkdir(parents=True)
            (panel/'distances.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in records))
            reports = [dict(model=m,arm=arm,reference_arm=ref,n_sources=2,n_pairs=14,undefined_draws=0,
                            numerator=1.75,denominator=4.,recovery=.4375,absolute_lo=.5,absolute_hi=3.,
                            recovery_lo=.25,recovery_hi=.5) for m in models]
            with (panel/'oracle_vocal_summary.csv').open('w',newline='') as stream:
                writer=csv.DictWriter(stream,fieldnames=reports[0])
                writer.writeheader()
                writer.writerows(reports)
            prior=[r for r in records if not r['row_id'].endswith('6')]
            check_oracle_vocal(dict(oracle_vocal='owner/example',items=items,models=models,prior_distances=prior),
                               root,root/'out')
            with (root/'out/oracle_vocal_k4.csv').open() as stream:
                rows=list(csv.DictReader(stream))
            self.assertEqual(len(rows),3)
            for r in rows:
                self.assertEqual((r['status'],r['original_rows'],r['additional_rows']),('MATCH','24','4'))
                self.assertEqual((float(r['denominator_lo']),float(r['denominator_hi'])),(2.,6.))

    def test_reference_with_other_variants_joins_only_on_the_eq_panel(self):
        rows, distances = [], []
        model = 'synthetic'
        for i in range(9):
            for variant in (0,1):
                key, sid = f'{i}-{variant}', str(i)
                arms = {'C':{'sha256':'C'+sid},'S':{'sha256':'S'+key}}
                if variant==1:
                    arms['DEEPAFX_ST_EQ']={'sha256':'E'+key}
                rows.append(dict(row_id=key,source_id=sid,arms=arms))
                for arm, pin in arms.items():
                    if arm=='C' or (i==8 and variant==1 and arm=='S'):
                        continue
                    distances.append(dict(row_id=key,source_id=sid,model=model,arm=arm,arm_sha=pin['sha256'],
                                          clean_sha='C'+sid,recipe='recipe',distance=2. if arm=='S' else 1.,
                                          floor=.5 if arm=='S' else .6))
        with TemporaryDirectory() as temp:
            out=Path(temp)
            scripts=Path(__file__).resolve().parents[3]/'scripts/lanes/c3'
            with patch.object(sys,'path',[str(scripts),*sys.path]):
                from run_vocal_panel_v34 import compact_resume
            lookup={r['row_id']:r for r in rows}
            packed=compact_resume(distances+distances[:1],lookup,[model],'recipe')
            self.assertEqual(len(packed),len(distances))
            with self.assertRaises(ValueError):
                compact_resume([dict(distances[0],arm_sha='changed')],lookup,[model],'recipe')
            main(dict(rows=rows,pin={'models':[model]},recipe='recipe',resume_compact=packed,summary_only=True),out)
            with (out/'vocal_summary.csv').open() as f:
                eq=next(r for r in csv.DictReader(f) if r['arm']=='DEEPAFX_ST_EQ')
            self.assertEqual((eq['n_arm_sources'],eq['n_target'],eq['n_sources'],eq['n_pairs']),('9','9','8','8'))
            self.assertAlmostEqual(float(eq['recovery']),2/3)
            with (out/'vocal_sources.csv').open() as f:
                sources={r['source_id']:r for r in csv.DictReader(f) if r['arm']=='DEEPAFX_ST_EQ'}
            self.assertEqual(len(sources),9)
            self.assertEqual((sources['8']['n_scored'],sources['8']['d_reference']),('1',''))
            self.assertEqual((float(sources['0']['numerator']),float(sources['0']['denominator'])),(1.,1.5))
            with (out/'vocal_focus_eq.csv').open() as f:
                paired={r['reference']:r for r in csv.DictReader(f)}
            self.assertEqual((paired['S']['n_sources'],float(paired['S']['hi'])),('8',-1.))
            self.assertEqual(paired['M1']['n_sources'],'0')
