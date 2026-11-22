"""C1-165 design-only CPU analysis from DEV_FIT scalars and metadata-only VAL counts."""
import argparse
import csv
import json
from pathlib import Path

from devfit32_inputs_v34 import OUT
from kaggle_v34 import collect, program, submit

H = 'IAD_PLABELS_VSTEM_SONIC_w0500'
BLEND = ['S','BLEND_A005','BLEND_01','BLEND_A015','BLEND_02','BLEND_A025','BLEND_03','BLEND_A035',
         'BLEND_04','BLEND_A045','BLEND_05','BLEND_06','BLEND_07','BLEND_08','BLEND_09','X']
BASE = OUT / 'devfit32_v34'
MODELS = ['htdemucs','scnet_small','melband_kj']


def table(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def specification():
    methods = [H,*BLEND]
    hc = table(BASE/'sc203-c3-v34-hc1-operating-quality32-k4-r1/round_two_source_arm_metric.csv')
    blend = table(BASE/'sc203-c3-v34-e3-blend16-full32-r1/focus_source_arm_metric.csv')
    whole = table(BASE/'sc203-c3-v34-e3-blend16-full32-r1/source_arm_metric.csv')
    profiles, distances = {}, {}
    for scope, baseline in [('FOCUS_union',blend),('vocal_panel',whole)]:
        records = [r for r in hc if r['scope']==scope and r['arm']==H]
        ids = {r['source_id'] for r in records}
        records += [r for r in baseline if r['arm'] in BLEND and r['source_id'] in ids]
        data = {s:{} for s in ids}
        for row in records:
            if row['metric'] in ('pq','mel_ssim','mmsnr') and row.get('complete','True')=='True' and row['value']:
                data[row['source_id']].setdefault(row['arm'],{})[row['metric']]=float(row['value'])
        assert len(ids)==(28 if scope=='FOCUS_union' else 17)
        assert all(set(arms)==set(methods) and all(set(m)=={'pq','mel_ssim','mmsnr'} for m in arms.values()) for arms in data.values())
        profiles[scope]=data
    for slug in ('vocal-hc1-prompt32-r1','vocal-blend-m132-resume-r1','vocal-post-mid32-r1','vocal-method32-resume-r2'):
        with (BASE/('sc203-c3-v34-'+slug)/'distances.jsonl').open() as f:
            for line in f:
                r=json.loads(line);a=r['arm']
                if a not in methods:continue
                key=(r['source_id'],r['row_id'],a,r['model'])
                if key in distances and distances[key]!=r['distance']:
                    raise ValueError('Conflicting pilot distance')
                distances[key]=r['distance']
    assert {k[0] for k in distances}==set(profiles['vocal_panel'])
    assert len(distances)==17*7*17*3 and all(v is not None for v in distances.values())
    counts={r['panel']:int(r['n_sources']) for r in table(OUT/'sonic_val_v35/panel_counts.csv') if r['history']=='held_out_for_design'}
    return dict(arms=methods,models=MODELS,profiles=profiles,distances=[[*k,v] for k,v in distances.items()],counts=counts)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('submit','collect'));p.add_argument('owner');p.add_argument('name')
    a=p.parse_args()
    if a.action=='submit':
        submit(a.owner,a.name,program(Path('src/lanes/c3/sonic_val_precision_v35.py'),specification(),'val_design'),timeout=1800)
    else:
        collect(a.owner,a.name,{'matched_precision.csv','localisation_scenarios.csv','result.json'},'val_design',OUT/'sonic_val_v35'/a.name,include_failed=True)
