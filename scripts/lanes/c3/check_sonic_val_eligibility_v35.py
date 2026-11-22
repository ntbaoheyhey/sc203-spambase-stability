"""Exercise the private C1-186 exporter with real technical IDs and exclusively artificial scores."""
import argparse
from contextlib import ExitStack
import csv
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from run_sonic_eval_v35 import EVALUATION_SHA, OUT, SHARDS, stage_spec
from run_sonic_val_analysis_v35 import C1_186_PIN, CREDITS_SHA, analysis_registration, registered_credits

sys.path.insert(0,str(Path('src/lanes/c3').resolve()))
from sonic_val_eligibility_v35 import ANALYSIS_SHA, AnalysisPopulation
from sonic_val_private_tables_v35 import analyse
from sonic_val_tables_v35 import ALPHA, ARMS, H, MODELS

LOC = 'vanthinhh/sc203-c3-v34-val-loc-eligibility-fixture'
MIX = 'vanthinhh/sc203-c3-v34-val-assess-mix-eligibility-fixture'
VOICE = 'vanthinhh/sc203-c3-v34-val-assess-vocal-eligibility-fixture'
ROLE = 'held_out_for_design'


def rows_csv(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def save_json(path, data):
    path.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')


def technical_grid(population):
    cache = {}
    for path in sorted(OUT.glob('sc203-c3-v34-val-native-x-*-r1/coverage.csv')):
        for r in rows_csv(path):
            key=r['row_id']
            if (key in cache or population.execution[key]['source_id']!=r['source_id'] or r['arm']!='X'
                    or any(r[k+'_status']!='READY' for k in ('pq','mel_ssim','mmsnr'))):
                raise ValueError('Unexpected or incomplete original native technical grid')
            cache[key]=r
    grid = {k for k,r in population.execution.items() if r['focus_union']}
    if cache.keys()!=grid:
        raise ValueError('Technical input differs from the original execution grid')
    counts={}
    for shard in SHARDS:
        keys={r['row_id'] for r in stage_spec([shard])['rows']}
        n=len(keys & population.ids)
        counts[shard]=dict(execution_rows=len(keys),eligible_rows=n,removed=len(keys)-n)
    return cache,counts


def write_artificial_streams(root, cache, population, credits, *, drop_excluded):
    folders={kind:root/ref.split('/')[1]/layout for kind,ref,layout in (
        ('loc',LOC,'val_localisation'),('mix',MIX,'val_method_scores'),('vocal',VOICE,'val_method_scores'))}
    for path in folders.values():
        path.mkdir(parents=True)
    candidates=[r['row_id'] for r in population.rows if r['vocal_label']=='vocal'
                and credits[r['source_id']]['credited_artist']]
    missing_mix,missing_local,missing_voice=candidates[:3]
    omitted=sorted(set(cache)-population.ids)
    base_status=dict(role=ROLE,roster_sha256=EVALUATION_SHA,scoring_support=[0,1320960])
    loc_errors={omitted[0]+'|'+MODELS[0]:'EXCLUDED_SYNTHETIC_ERROR'} if not drop_excluded else {}
    save_json(folders['loc']/'status.json',dict(base_status,ref=LOC,reference='z(C)',missing_rows={},errors=loc_errors))
    counts={'mix':0,'vocal':0}
    with ExitStack() as ctx:
        loc=ctx.enter_context((folders['loc']/'records.jsonl').open('w'))
        method={k:ctx.enter_context((folders[k]/name).open('w')) for k,name in
                [('mix','mixture.jsonl'),('vocal','vocal.jsonl')]}
        raw={k:ctx.enter_context((folders[k]/'records.jsonl').open('w')) for k in method}
        def write(stream,record):
            stream.write(json.dumps(record,separators=(',',':'),allow_nan=False)+'\n')
        def component(kind, common, record_arm, name, values):
            ident=dict(role=ROLE,source_id=common['source_id'],support=[0,1320960],
                       audio={'sha256':record_arm['audio_sha256']},c={'sha256':record_arm['clean_sha256']})
            write(raw[kind],dict(row_id=common['row_id'],arm=record_arm['arm'],component=name,
                                 recipe='synthetic',input_identity=ident,values=values))
            counts[kind]+=1
        for key,metadata in sorted(cache.items()):
            excluded=key not in population.ids
            if drop_excluded and excluded:
                continue
            row=population.execution[key]
            common=dict(row_id=key,source_id=row['source_id'])
            is_vocal=row['vocal_label']=='vocal'
            offset=int(row['source_id'])%17/200
            if is_vocal:
                for model in MODELS:
                    missing=key==missing_local and model==MODELS[0]
                    base=1000. if excluded else offset
                    write(loc,dict(common,reference='z(C)',separator=model,d_X_C=base+.1,d_C_C=0.,
                                   d_Cv_C=base+.2,d_S_C=base+.4,d_S_Cv=None if missing else base+.3,
                                   floor=base+.01,reason='FIXTURE_MISSING_QUARTET' if missing else ''))
            for arm,alpha in zip((H,*ARMS),(.55,*ALPHA)):
                audio=(metadata['x_sha256'] if arm=='X' else hashlib.sha256((key+'/'+arm).encode()).hexdigest())
                record_arm=dict(arm=arm,clean_sha256=metadata['c_sha256'],audio_sha256=audio)
                pq=10000. if excluded and arm==H else float(alpha)+offset
                mel=.8+offset if arm==H else .3+float(alpha)*.2
                missing=key==missing_mix and arm==H
                snr=None if missing else (2. if arm==H else 3.*float(alpha))
                write(method['mix'],dict(common,**record_arm,pq=pq,mel_ssim=mel,mmsnr=snr,
                                         reason='FIXTURE_MISSING_FIDELITY' if missing else ''))
                component('mix',common,record_arm,'pq',dict(pq=pq))
                component('mix',common,record_arm,'fidelity',dict(mel_ssim=mel,mmsnr=snr))
                if is_vocal:
                    for model in MODELS:
                        missing=key==missing_voice and arm==H and model==MODELS[1]
                        v=None if missing else (offset+.6 if arm==H else .2+float(alpha)*.2)
                        voice_arm=dict(record_arm,audio_sha256='a'*64) if excluded else record_arm
                        write(method['vocal'],dict(common,**voice_arm,separator=model,reference='z(C)',d_to_C=v,
                                                   reason='FIXTURE_MISSING_VOICE' if missing else ''))
                        component('vocal',common,voice_arm,model,dict(distance=v,distance_k4=v))
    for kind,ref in [('mix',MIX),('vocal',VOICE)]:
        scope=dict(base_status,ref=ref,release='C1-183')
        gaps=[] if drop_excluded else [[omitted[0],'shared','EXCLUDED_FIXTURE_RELEASE']]
        save_json(folders[kind]/'result.json',dict(population=scope,kind=kind,recipe='synthetic',
                                                   n_complete=counts[kind],missing_at_release=gaps))
    return counts,dict(mixture=missing_mix,quartet=missing_local,vocal=missing_voice)


def exercise(draws=11):
    roster, eligible_ids = analysis_registration()
    credits = registered_credits()
    population = AnalysisPopulation(roster, eligible_ids)
    spec = dict(
        ref='vanthinhh/sc203-c3-v34-val-tables-eligibility-fixture',
        streams=[
            dict(kind='localisation', ref=LOC, path='val_localisation/records.jsonl'),
            dict(kind='mixture', ref=MIX, path='val_method_scores/mixture.jsonl'),
            dict(kind='vocal', ref=VOICE, path='val_method_scores/vocal.jsonl'),
        ],
        native_x=[],
        roster=roster, roster_sha256=EVALUATION_SHA,
        analysis_row_ids=eligible_ids, analysis_manifest_sha256=ANALYSIS_SHA,
        credits=credits, credit_sha256=CREDITS_SHA,
        analyses=['localisation', 'floor', 'mixture', 'vocal'],
        draws=draws, seed=20261120,
    )
    cache,shards=technical_grid(population)
    digest={}; raw_counts={}
    with TemporaryDirectory() as temp:
        for label,drop in [('full',False),('explicit_deletion',True)]:
            root=Path(temp)/label
            raw_counts[label],missing=write_artificial_streams(root,cache,population,credits,drop_excluded=drop)
            out=root/'export'
            analyse(spec,root,out)
            digest[label]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.glob('*.csv')}
            status=json.loads((out/'status.json').read_bytes())
            assert status['analysis_manifest_sha256']==ANALYSIS_SHA and status['execution_manifest_sha256']==EVALUATION_SHA
            assert set(status['excluded_row_ids'])==population.execution.keys()-population.ids
            eligible_components=(1562*17*2)+(1477*17*3)
            assert status['original_method_components_verified']==eligible_components
            with (out/'membership.csv').open(newline='') as f:
                missed=set()
                for r in csv.DictReader(f):
                    assert r['row_id'] in population.ids
                    if r['measurement_reason']:
                        missed.add(r['row_id'])
                        assert r['included']=='False' and float(r['weight'])==0
                assert missed==set(missing.values())
            pooled=[r for r in rows_csv(out/'coverage.csv') if r['panel'] in ('focus_union','vocal')]
            for r in pooled:
                voice=r['panel']=='vocal'
                assert (int(r['eligible_tracks']),int(r['eligible_variants']))==((211,1477) if voice else (275,1562))
                expected=(207,1449,196) if voice else (271,1534,258)
                assert tuple(int(r[k]) for k in ('eligible_credit_known_tracks','eligible_credit_known_variants','eligible_credits'))==expected
                missing_n=int(r['analysis']=='mix_primary' or
                              (r['analysis'] in ('localisation','separator_floor') and r['separator']==MODELS[0]) or
                              (r['analysis']=='vocal_method' and r['separator']==MODELS[1]))
                assert int(r['missing_measurement_variants'])==missing_n
                assert int(r['finite_paired_variants'])==int(r['eligible_variants'])-missing_n
                assert int(r['retained_variants'])==(
                    int(r['eligible_variants']) if r['weighting']=='equal_track_all' else expected[1])-missing_n
        assert digest['full']==digest['explicit_deletion']
    assert set(digest['full'])=={'localisation.csv','floors.csv','matched.csv','membership.csv','coverage.csv'}
    retained=len(set(cache)&population.ids)
    return dict(scope='C1-186 technical grid, artificial measurements only',measured_outcomes_read=0,
                release_pin=C1_186_PIN,execution_manifest_sha256=EVALUATION_SHA,analysis_manifest_sha256=ANALYSIS_SHA,
                registration=status['registration'],primary_shards=shards,
                technical_native_x=dict(execution_rows=len(cache),eligible_rows=retained,
                    original_ready_cells=len(cache)*3,eligible_ready_cells=retained*3),
                excluded_row_ids=status['excluded_row_ids'],fixture_missing=missing,fixture_draws=draws,
                synthetic_original_components=raw_counts,synthetic_eligible_components_verified=eligible_components,
                equal_to_explicit_deletion=sorted(digest['full']),synthetic_pooled_coverage=pooled)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    evidence=exercise()
    args.out.mkdir(parents=True,exist_ok=True)
    save_json(args.out/'result.json',evidence)
    print('C1-186',evidence['technical_native_x'],'verified',evidence['equal_to_explicit_deletion'],flush=True)
