"""Exercise the registered VAL table producer with the outcome-free C1-177 example."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

import numpy as np

from run_sonic_eval_v35 import EVALUATION_SHA, OUT, SHARDS, stage_spec

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'src/lanes/c3'))
from sonic_val_tables_v35 import ALPHA, ARMS, DRAWS, H, LOCAL_ENDPOINTS, MODELS, SEED, write_registered_tables

FIXTURE_PIN = 'deea6910debeae6a94d71ca227beff2f12aee23c'
IDS = ('1234846_deg2','1234846_deg3','1092626_deg1')
MODEL = MODELS[0]


def fixture_inputs(roster):
    """Only row identities and panel flags come from VAL. All scalar values here are synthetic."""
    wanted = {r['row_id']:r for r in roster if r['row_id'] in IDS}
    rows = [wanted[k] for k in IDS]
    if any(r['vocal_label']!='vocal' or r['focus_fault']!='dark' for r in rows):
        raise ValueError('C1-177 example identities differ from frozen metadata')
    loc, mix, voice = [], [], []
    grid = (0,.5,.5,1,.8,.6,.4,.2,.1,.2,.4,.6,.8,.9,.95,1)
    for j,r in enumerate(rows):
        base = dict(row_id=r['row_id'],source_id=r['source_id'])
        loc.append(dict(base,separator=MODEL,reference='z(C)',d_X_C=.2*(j+1),d_C_C=0.,
                        d_Cv_C=(.2,.4,.8)[j],d_S_C=(.5,.6,.7)[j],d_S_Cv=(.35,.3,.42)[j]))
        for index,arm in enumerate((H,*ARMS)):
            pq = (.8,2.2,-.5)[j] if arm==H else grid[index-1]
            mel = .5 if arm==H else float(ALPHA[index-1])
            snr = 3. if arm==H else 8*(1-float(ALPHA[index-1]))
            mix.append(dict(base,arm=arm,pq=pq,mel_ssim=mel,mmsnr=snr))
            for model in MODELS[:2]:
                voice.append(dict(base,arm=arm,separator=model,reference='z(C)',d_to_C=.75 if arm==H else .1+mel))
    return rows,loc,mix,voice


def run_fixture(draws=DRAWS):
    full = stage_spec(SHARDS)['rows']
    by_source = Counter(r['source_id'] for r in full)
    histogram = Counter(by_source.values())
    single = Counter((r['source_id'],r['focus_fault']) for r in full if r['focus_fault'] is not None)
    by_fault = defaultdict(set)
    for s, fault in single: by_fault[s].add(fault)
    repeated = sum(n==2 for n in single.values())
    all_four = sum(len(faults)==4 for faults in by_fault.values())
    assert len(full)==1580 and len(by_source)==279 and histogram=={1:46,2:17,3:3,7:213}
    assert repeated==25 and all_four==0

    rows,loc,mix,voice = fixture_inputs(full)
    member_rows = []
    counts = {}
    expected_weights = ({IDS[0]:.25,IDS[1]:.25,IDS[2]:.5},{IDS[0]:.5,IDS[1]:0.,IDS[2]:.5})
    expected_draws = np.random.default_rng(SEED).integers(2,size=(draws,2))
    # In lexicographic source order the first track is 1092626 and the second is 1234846.
    only_low = np.all(expected_draws==0,axis=1)
    only_high = np.all(expected_draws==1,axis=1)
    for incomplete, case in enumerate(('fixture_all_three','fixture_missing_second_variant')):
        locations = [dict(r) for r in loc]
        mixtures = [dict(r) for r in mix]
        vocals = [dict(r) for r in voice]
        if incomplete:
            locations[1]['d_S_C']=None
            next(r for r in vocals if r['row_id']==IDS[1] and r['arm']==ARMS[3] and r['separator']==MODEL)['d_to_C']=None
        with TemporaryDirectory() as folder:
            table = write_registered_tables(folder,rows,localisation=locations,mixture=mixtures,vocal=vocals,faults=['dark'],
                                            separators=MODELS[:2],draws=draws)
            with (Path(folder)/'membership.csv').open() as stream:
                exported = [r for r in csv.DictReader(stream) if r['analysis']=='localisation' and r['separator']==MODEL]
            assert {r['row_id']:float(r['weight']) for r in exported}==expected_weights[incomplete]
            with (Path(folder)/'matched.csv').open() as stream:
                actual = next(csv.DictReader(stream))
            assert int(actual['n_variants'])==3 and json.loads(actual['alpha_plateaus'])==[[.05,.1]]
        selected = [r for r in table['membership'] if r['analysis']=='localisation' and r['separator']==MODEL]
        assert {r['row_id']:r['weight'] for r in selected}==expected_weights[incomplete]
        assert {r['row_id'] for r in selected if r['included']}=={k for k,v in expected_weights[incomplete].items() if v}
        levels = {r['endpoint']:r for r in table['localisation'] if r['separator']==MODEL}
        assert set(levels)==set(LOCAL_ENDPOINTS)
        n=3-incomplete
        assert all(r['n_tracks']==2 and r['n_variants']==n for r in levels.values())
        direct = np.array([[r['d_X_C'],r['d_C_C'],r['d_Cv_C'],r['d_S_C'],r['d_Cv_C'],r['d_S_Cv'],
                            r['d_Cv_C']-r['d_S_Cv'],r['d_S_C']-r['d_X_C']] for r in loc])
        expected = np.array([direct[2],direct[0] if incomplete else direct[:2].mean(axis=0)])
        ordered = [levels[k] for k in LOCAL_ENDPOINTS]
        np.testing.assert_allclose([r['estimate'] for r in ordered],expected.mean(axis=0),rtol=0,atol=1e-14)
        np.testing.assert_allclose([[r['ci95_low'] for r in ordered],[r['ci95_high'] for r in ordered]],
                                   np.quantile(expected[expected_draws].mean(axis=1),[.025,.975],axis=0),atol=1e-14)
        for r in selected:
            member_rows.append(dict(case=case, row_id=r['row_id'],source_id=r['source_id'],included=r['included'],
                                    equal_track_weight=r['weight'],n_tracks=2,n_variants=n,synthetic=True))
        both = [r for r in table['matched'] if r['separator'] is None]
        assert len(both)==2 and all(r['n_variants']==3 and r['n_tracks']==2 for r in both)
        assert all(abs(r['matching_pq']-.5)<1e-12 and len(r['alpha_roots'])>2 and r['alpha_plateaus']==[[.05,.10]] for r in both)
        assert all(r['n_cross']==int(np.sum(~(only_low|only_high))) for r in both)
        assert abs(both[0]['best_blend_endpoint']-max(both[0]['alpha_roots']))<1e-12
        assert abs(both[1]['best_blend_endpoint']-8*(1-min(both[1]['alpha_roots'])))<1e-12
        primary_voice=next(r for r in table['matched'] if r['separator']==MODEL)
        other_voice=next(r for r in table['matched'] if r['separator']==MODELS[1])
        assert primary_voice['n_variants']==n and other_voice['n_variants']==3
        assert abs(primary_voice['best_blend_endpoint']-(.1+min(primary_voice['alpha_roots'])))<1e-12
        assert abs(primary_voice['oriented_effect']-(primary_voice['best_blend_endpoint']-primary_voice['hc1_endpoint']))<1e-12
        assert abs(primary_voice['matching_pq']-(.15 if incomplete else .5))<1e-12 and abs(other_voice['matching_pq']-.5)<1e-12
        assert primary_voice['n_cross']==int(np.sum(~only_low if incomplete else ~(only_low|only_high)))
        assert all(r['n_cross']+r['n_missing_intersection']==draws for r in table['matched'])
        counts[case]=dict(n_tracks=2,n_variants=n,localisation_columns=len(levels))

    metadata = dict(scope='SYNTHETIC C1-177 fixture; real row IDs and registration metadata only',
                    measured_outcomes_read=0, fixture_commit=FIXTURE_PIN, roster_sha256=EVALUATION_SHA,
                    registered_tracks=len(by_source),registered_variants=len(full),variants_per_track_histogram=dict(sorted(histogram.items())),
                    repeated_single_fault_track_pairs=repeated,tracks_with_all_four_single_faults=all_four,
                    fixture_cases=counts,bootstrap_draws=draws,seed=SEED,checked_direct_A_and_B=True,
                    checked_weighted_point_and_track_resampled_intervals=True,checked_endpoint_specific_pq=True,
                    checked_all_crossings_plateaus_and_missing_draws=True)
    return metadata, member_rows


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('fixture',))
    p.parse_args()
    result, members = run_fixture()
    out = OUT / 'c1-177-weighting-fixture'
    out.mkdir(exist_ok=True, parents=True)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    with (out/'membership.csv').open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(members[0]),lineterminator='\n')
        wr.writeheader();wr.writerows(members)
    print('C1-177 outcome-free example',result['fixture_cases'],out)
