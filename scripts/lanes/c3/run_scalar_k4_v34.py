"""Launch the C1-103 check using original per-variant E3 and S scores."""
import argparse
import csv
import hashlib
import io
import json
import math
import subprocess
from pathlib import Path

from devfit32_inputs_v34 import E3_VISQOL_REF, OUT, cohort, e3_visqol_rows, scalars
from kaggle_v34 import collect, program, submit


def original_blend_grid(members, lock, s_metrics=()):
    """Project legacy fast scores and the original available blend PQ coordinates."""
    grid = {'S','X',*[f'BLEND_{i:02d}' for i in range(1,10)]}
    fast = ['blend-m1-fast-r1', *[f'blend-m1-p{i:03}-fast-r1' for i in range(2,9)]]
    allowed = {job: grid for job in fast}
    allowed['reference28-full-r3'] = {'S','X'}
    for job in ('blend-m1-full-s0-r1','blend-m1-full-s1-r1'):
        allowed[job] = grid - {'S','X'}
    records, pins = {}, {}
    for job, arms in allowed.items():
        p = OUT/'jobs'/('c3-v33-'+job)/'collected/c3-v33-devfit-scores/result.json'
        batch = json.loads(p.read_text())
        assert batch['status'] == 'COMPLETE' and batch['split_lock_sha256'] == lock
        for row in batch['rows']:
            key, arm = row['row_id'], row['arm']
            if arm not in arms:
                continue
            assert row['source_id'] == members[key]['source_id'] and row['score_support'] == [0,1320960]
            assert row['split'] == 'DEV_FIT' and not row.get('gain_fit') and row.get('alignment','raw') == 'raw'
            slot = (key, arm)
            wave = (row['audio_pins']['C']['sha256'], row['audio_pins'][arm]['sha256'])
            if job in fast:
                assert slot not in records
                records[slot] = dict(mel_ssim=row['mel_ssim'], mmsnr=row['mmsnr']['value'])
                if arm=='S' and s_metrics:
                    records[slot].update({m:v for m,v in scalars(row) if m in s_metrics and v is not None})
                pins[slot] = wave
            else:
                assert wave == pins[slot] and 'pq' not in records[slot]
                records[slot]['pq'] = row['audiobox']['PQ']
    with (OUT/'devfit32_v34/sc203-c3-v34-reference32-r1/scores.jsonl').open() as f:
        for line in f:
            row = json.loads(line)
            if row['component'] == 'pq' and row['arm'] in ('S','X'):
                key, arm = row['row_id'], row['arm']
                assert members[key]['source_id'] == row['source_id'] and 'pq' not in records[key,arm]
                records[key,arm]['pq'] = row['values']['pq']
    assert records.keys() == {(k,a) for k in members for a in grid}
    for arm in grid:
        assert sum('pq' in records[k,arm] for k in members) == (224 if arm in ('S','X') else 28)
    return [[k, a, record] for (k,a), record in sorted(records.items())]


def original_s(members, lock):
    """Project the original S score records onto the requested columns for transport."""
    jobs = ['blend-m1-fast-r1', *[f'blend-m1-p{i:03}-fast-r1' for i in range(2,9)]]
    rows = {}
    for job in [*jobs, 'reference28-full-r3']:
        path = OUT/'jobs'/('c3-v33-'+job)/'collected/c3-v33-devfit-scores/result.json'
        body = json.loads(path.read_text())
        assert body['split_lock_sha256'] == lock and body['status'] == 'COMPLETE'
        for row in body['rows']:
            if row['arm'] != 'S':
                continue
            k = row['row_id']
            assert row['split']=='DEV_FIT' and row['score_support']==[0,1320960]
            assert members[k]['source_id']==row['source_id']
            if job == 'reference28-full-r3':
                rows[k]['pq'] = row['audiobox']['PQ']
                continue
            assert k not in rows
            rows[k] = dict(mel_ssim=row['mel_ssim'], mmsnr=row['mmsnr']['value'], kl=row['kl'])
            if 'xband' in members[k]['types']:
                rows[k]['attr.xband.cosine_abs_error_after'] = row['attributes']['metrics']['xband']['values']['cosine_abs_error_after']
    path = OUT/'devfit32_v34/sc203-c3-v34-reference32-r1/scores.jsonl'
    with path.open() as stream:
        for line in stream:
            row = json.loads(line)
            if (row['arm'], row['component']) == ('S','pq'):
                k = row['row_id']
                assert members[k]['source_id']==row['source_id'] and 'pq' not in rows[k]
                rows[k]['pq'] = row['values']['pq']
    assert rows.keys()==members.keys() and all('pq' in values for values in rows.values())
    return rows


def original_blend_distances(members,lock, *, include_e3=False):
    """Read the original 16-knot stem distances, optionally with the first frozen E3 arm."""
    def original(ref):
        return json.loads(subprocess.check_output(['git','show',ref]))
    c4=original('86c5e7ee047df24a8929167afbcd9d2ec99a7e58:outputs/lanes/c4/requests/v34_post_full.json')
    assert c4['split_lock_sha256']==lock
    keys={k for k,r in members.items() if r['vocal_label']=='vocal'}
    target='IAD_SONIC_w0250'
    pins={r['row_id']:{a:r['arms'][a]['sha256'] for a in ('C',*c4['blend_alpha'])}
          for r in c4['items'] if r['row_id'] in keys}
    if include_e3:
        c2=original('9354778c61c431836c958e0e5ac002f11c5c308f:outputs/lanes/c2/requests/v34_e3_iad_devfit32_full.json')
        assert c2['split_lock_sha256']==lock
        for r in c2['items']:
            if r['row_id'] in keys:
                item=pins[r['row_id']]
                assert item['C']==r['arms']['C']['sha256']
                item[target]=r['arms'][target]['sha256']
    models=json.loads(Path('src/lanes/c3/eval/separator_pins.json').read_text())['models']
    values={}; recipes=set()
    for slug in ('vocal-method32-resume-r2','vocal-blend-m132-resume-r1','vocal-post-mid32-r1'):
        folder=OUT/'devfit32_v34'/('sc203-c3-v34-'+slug)
        with (folder/'distances.jsonl').open() as f:
            for r in map(json.loads,f):
                k,a,m=r['row_id'],r['arm'],r['model']
                if k not in keys or a not in pins[k] or a=='C':
                    continue
                assert members[k]['source_id']==r['source_id'] and m in models
                assert r['arm_sha']==pins[k][a] and r['clean_sha']==pins[k]['C'] and (k,a,m) not in values
                assert math.isfinite(r['distance']) and math.isfinite(r['floor'])
                values[k,a,m]=[r['distance'],r['floor']]
                recipes.add(r['recipe'])
    assert len(recipes)==1 and len(keys)==119 and len(c4['blend_alpha'])==16
    arms=list(c4['blend_alpha'])
    if include_e3:
        arms.append(target)
    assert values.keys()=={(k,a,m) for k in keys for a in arms for m in models}
    return dict(models=models,alpha=c4['blend_alpha'],recipe=next(iter(recipes)),
                distances=[[*key,*v] for key,v in values.items()])


def original_matched_vocal(members,lock):
    plan=original_blend_distances(members,lock,include_e3=True)
    pin='78abe7cd2753c291bf42ea5524189172962aae17'
    data=subprocess.check_output(['git','show',pin+':outputs/lanes/c2/v34_vocal_matched_controls/blend_grids_iads_full17.csv'],text=True)
    reports=[r for r in csv.DictReader(io.StringIO(data)) if r['blend_nodes']=='16' and
             r['reference']=='blend' and float(r['e3_w'])==.25]
    assert len(reports)==3 and {r['model'] for r in reports}==set(plan['models'])
    return dict(plan,arm='IAD_SONIC_w0250',reported=reports)


def frozen_blend_stem_inputs(members,lock,freeze):
    plan=original_blend_distances(members,lock)
    ids={v['source_id'] for v in members.values() if v['vocal_label']=='vocal'}
    def table(pin,job,name):
        path=f'outputs/lanes/c3/devfit32_v34/sc203-c3-v34-{job}/{name}.csv'
        body=subprocess.check_output(['git','show',pin+':'+path],text=True)
        return csv.DictReader(io.StringIO(body))
    baseline='a984b754dca266ba3de8b162374bf0d2d71e4d9c'
    stems=table('799188d584da6fb06953b217f37f1061cfe92f20','vocal-joint17-r1','vocal_sources')
    plan['published_stems']=[[r['source_id'],r['arm'],r['model'],float(r['d_arm']),float(r['floor'])]
                             for r in stems if r['arm'] in plan['alpha'] and r['n_scored']==r['n_variants']=='7']
    mixes=table(baseline,'allarms-full32-r1','source_arm_metric')
    plan['published_pq']=[[r['source_id'],r['arm'],float(r['value'])] for r in mixes
                          if r['source_id'] in ids and r['arm'] in plan['alpha'] and r['metric']=='pq'
                          and r['n_variants']==r['n_eligible']=='7']
    target=freeze['arm']
    candidates=table(freeze['published_commit'],'hc1-operating-focus-r1','round_two_source_arm_metric')
    plan['published_pq'].extend([r['source_id'],target,float(r['value'])] for r in candidates
                                if r['scope']=='vocal_panel' and r['arm']==target and r['metric']=='pq'
                                and r['complete']=='True' and r['n_variants']==r['n_eligible']=='7')
    prior,=(r for r in table(baseline,'hc1-frozen0500-k4-r1','frozen_operating_k4')
            if r['scope']=='vocal_panel' and r['arm']==target)
    assert prior['k4_status']=='MATCH' and prior['n_sources']=='17' and prior['n_pairs']=='119'
    plan.update(arm=target,freeze_commit=freeze['freeze_commit'],checkpoint_sha256=freeze['checkpoint'],
                published_target_pq=float(prior['target_pq']),published_support=int(prior['supported_draws']),
                published_mix_wins=int(prior['joint_wins']))
    return plan


def published_mix_stem_margins():
    """Read the two previously released counts independently of the draw intersection."""
    def release(commit, path):
        csv_text = subprocess.check_output(['git','show',commit+':outputs/lanes/c3/devfit32_v34/'+path],text=True)
        return list(csv.DictReader(io.StringIO(csv_text)))
    arm='IAD_SONIC_w0250'
    mix, = (r for r in release('75721af00ee96409c7fde8165050964016439bfe',
            'sc203-c3-v34-operating-e3-fit-vocal-r1/operating_points.csv') if r['arm']==arm and r['scope']=='vocal_panel')
    stems = release('fcf9785f6768863e2c510d4fad1aee32c4f1309f','sc203-c3-v34-vocal-blend-k4-r1/vocal_blend_k4.csv')
    assert len(stems)==3 and len({r['model'] for r in stems})==3 and all(r['k4_status']=='MATCH' for r in stems)
    assert all(r['arm']==arm and (r['n_sources'],r['n_pairs'],r['draws'],r['seed'])==
               ('17','119','10000','20261120') for r in [mix,*stems])
    stem_count, = {int(r['all_three_closer_draws']) for r in stems}
    stem_support, = {int(r['supported_draws']) for r in stems}
    return dict(mix_wins=int(mix['joint_wins']),stem_wins=stem_count,
                mix_supported=int(mix['supported_draws']),stem_supported=stem_support)


def frozen_round_two_plan(lock):
    """Bind the C2-147 decision, submitted checkpoint and tables that supplied the decision."""
    pin = '358a4e64bb7094e3f13d962421bdbb89daa95906'
    def at(commit, path):
        return subprocess.check_output(['git','show',commit+':'+path],text=True)
    decision = json.loads(at(pin,'outputs/lanes/c2/jobs/c2-v34-r2-selection-focus-r1/collected/round2-selection/result.json'))
    request = json.loads(at(decision['request_commit'],'outputs/lanes/c2/requests/v34_r2_prompt_vocal_devfit32_full.json'))
    arm = decision['selected_arm']
    assert decision['status']=='COMPLETE_ROUND2_SELECTION' and decision['decision']=='C2-141'
    assert request['renderer_provenance']['checkpoint_sha256']==decision['checkpoint_sha256']
    assert request['split']=='DEV_FIT' and not request['gate_eligible'] and request['split_lock_sha256']==lock
    assert arm in request['requested_comparisons']['operating_point']['target_arms']
    assert arm.rsplit('_w',1)[1] == f"{round(decision['selected_w']*1000):04d}"
    def published(name):
        body=at(decision['c3_commit'],decision['c3_output']+'/'+name+'.csv')
        return [r for r in csv.DictReader(io.StringIO(body)) if r['arm']==arm]
    margins = at('47ccf6c3cf','outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend16-full32-r1/focus_type_margins.csv')
    limits = {r['metric']:dict(reference='S',direction='upper',margin=float(r['ni_margin']),label=r['type'])
              for r in csv.DictReader(io.StringIO(margins))}
    limits['pq'] = dict(reference='DFT0_SONIC',direction='lower',margin=-.05)
    limits['kl'] = dict(reference='S',direction='upper',margin=.0002743315)
    batch = 'vanthinhh/sc203-c3-v34-hc1-prompt-vocal-pq32-r1'
    manifest = json.loads(at(decision['c3_commit'],'outputs/lanes/c3/devfit32_v34/'+batch.split('/')[1]+'/result.json'))
    assert manifest['complete']==manifest['requested']==1792 and manifest['split_lock']==lock
    return dict(arm=arm,weight=decision['selected_w'],checkpoint=decision['checkpoint_sha256'],freeze_commit=pin,
                request_commit=decision['request_commit'],
                published_commit=decision['c3_commit'],batch=batch,plan_id=manifest['plan_id'],
                batch_arms=request['requested_comparisons']['operating_point']['target_arms'],
                fixed='vanthinhh/sc203-c3-v34-dft0-pq-fast32-r1',limits=limits,
                points=published('operating_points'),roots=published('operating_crossings'),guards=published('operating_guards'))


def reported_ablation_source_counts(plan):
    pin='d4dc84e27790f25ec29214982c9807624c39a759'
    reports={}
    for name in ('no-vocal','no-prompt'):
        folder=f'outputs/lanes/c2/jobs/c2-v34-r2-{name}-source-pairs-r1/collected/round2-source-pairs/'
        def read(filename):
            return subprocess.check_output(['git','show',pin+':'+folder+filename],text=True)
        result=json.loads(read('result.json'))
        assert result['status']=='COMPLETE_ROUND2_SOURCE_PAIRS' and result['selected_arm']==plan['arm']
        assert result['freeze_commit']==plan['freeze_commit'] and result['selected_w']==plan['weight'] and result['control']==name
        family=result['control_grid'][0].rsplit('_w',1)[0]
        assert result['control_grid']==[f'{family}_w{w:04d}' for w in (0,250,500,750,1000)]
        point=result['panels']['FOCUS_union']['matched_panel_pq']
        source_rows=[r for r in csv.DictReader(io.StringIO(read('paired_sources.csv')))
                     if r['scope']=='FOCUS_union' and r['comparison']=='matched_panel_pq']
        assert len({r['source_id'] for r in source_rows})==len(source_rows)==point['evaluated_sources']==28
        assert sum(int(r['n_variants']) for r in source_rows)==point['evaluated_pairs']==140
        reports[family]=dict(target_pq=point['target_pq'],both=point['both_higher_sources'],
                             lower_lsd=point['lsd']['favorable_sources'],rows=source_rows)
    return dict(commit=pin,controls=reports)


def published_scalar_power(plan,lock):
    pin='3cbfc3ab0151defbdd0c75c8de0c8f79a76f6500'
    path='outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-scalar-power-r1/frozen_scalar_power.csv'
    raw=subprocess.check_output(['git','show',pin+':'+path],text=True)
    table=list(csv.DictReader(io.StringIO(raw)))
    assert len(table)==65
    for row in table:
        assert row['arm']==plan['arm']
        assert row['status']=='EMPIRICAL_TEN_TEST_UPPER_BOUND' and row['source_weights']=='uniform'
        assert row['split_lock']==lock and row['freeze_commit']==plan['freeze_commit'] and row['checkpoint_sha256']==plan['checkpoint']
        assert (row['seed'],row['draws'],row['grid_points'],row['n_fit'],row['n_pairs'])==('20261120','10000','16','28','140')
    return dict(commit=pin, rows=table)


def reported_frozen_design(plan,lock):
    published=published_scalar_power(plan,lock)
    design=[r for r in published['rows'] if r['fidelity_scenario']=='ASSUMED_LARGE'
            and r['guard_scenario']=='ZERO' and float(r['assumed_pq_vs_dft'])==0]
    assert len(design)==5 and {int(r['total']) for r in design}=={64,90,128,192,256}
    for row in design:
        for metric in ('raw_kl','dark_error','xband_error','comp_error','volume_error'):
            assert float(row['assumed_'+metric+'_minus_s'])==0
    return dict(commit=published['commit'], rows={r['total']:r for r in design})


def reported_full_design(plan,lock,ref):
    from guard_c3 import guard
    owner,slug=ref.split('/')
    guard(owner,ref)
    with (OUT/'devfit32_v34'/slug/'joint_power.csv').open() as stream:
        rows=[r for r in csv.DictReader(stream) if r.get('status')=='EMPIRICAL_FULL_RULE_SCENARIO'
              and r['fidelity_scenario']=='ASSUMED_LARGE' and r['guard_scenario']=='ZERO'
              and float(r['assumed_pq_vs_dft'])==0.]
    selected={r['total']:r for r in rows}
    if not rows or len(selected)!=len(rows) or not set(selected)<=set(map(str,(64,90,128,192,256))):
        raise ValueError('Expected distinct completed full-rule design rows')
    for r in rows:
        assert (r['arm'],r['freeze_commit'],r['checkpoint_sha256'],r['split_lock'])==(
            plan['arm'],plan['freeze_commit'],plan['checkpoint'],lock)
        assert (r['seed'],r['draws'],r['n_fit'],r['n_pairs'],r['grid_points'],r['source_weights'])==(
            '20261120','10000','28','140','16','uniform')
        for field in ('visqol','fad','raw_kl','dark_error','xband_error','comp_error','volume_error'):
            assert float(r['assumed_'+field+'_minus_s'])==0.
    return dict(ref=ref,rows=selected)


def reported_visqol(pin):
    raw = subprocess.check_output(['git','show',pin+':outputs/lanes/c2/v34_visqol_matched_controls.csv'],text=True)
    reported = []
    for scope in ('DEV_FIT32','FOCUS_union'):
        rows = {r['reference']:r for r in csv.DictReader(io.StringIO(raw))
                if r['scope']==scope and float(r['target_w'])==.25}
        both = rows['both']
        iads, shuffle = both['first_family'], both['second_family']
        assert (both['target_family'],iads,shuffle)==('IAD_SONIC','IAD_S_SONIC','IAD_SHUFFLE_SONIC')
        assert both['point_supported']=='True' and int(both['supported_draws'])==int(both['both_draws'])
        roots = json.loads(both['mean_pq_roots'])
        reported.append(dict(scope=scope,metric='visqol',n_sources=both['n_sources'],n_pairs=both['n_pairs'],
                             draws=both['draws'],seed=both['seed'],target_pq=both['target_pq'],
                             target_visqol=both['target_visqol'],both_supported=both['both_draws'],
                             iads_only=both['first_only'],shuffle_only=both['second_only'],neither=both['neither'],
                             positive_draws=both['positive_draws'],smaller_gap=both['delta_visqol'],
                             e3_minus_iads=rows[iads]['delta_visqol'],e3_minus_shuffle=rows[shuffle]['delta_visqol'],
                             conditional_lo=both['conditional_lo'],conditional_hi=both['conditional_hi'],
                             iads_w_intervals=json.dumps(roots[iads]),shuffle_w_intervals=json.dumps(roots[shuffle])))
    return reported


def component_plan_id(ref, lock, count):
    status=json.loads((OUT/'devfit32_v34'/ref.split('/')[1]/'result.json').read_text())
    assert status['status']=='COMPLETE' and status['split_lock']==lock and not status['failures']
    assert status['complete']==status['requested']==count
    return status['plan_id']


def ablation_components(lock):
    controls = []
    for name,reference,family,owner in [('no-prompt','H-C1','IAD_PNULL_VSTEM_SONIC','cementtttt'),
                                        ('no-vocal','H-C2','IAD_PLABELS_VNULL_SONIC','vanthinhh')]:
        ref = f'{owner}/sc203-c3-v34-{name}-pq-fast32-r1'
        controls.append(dict(name=name,reference=reference,family=family,ref=ref,plan_id=component_plan_id(ref,lock,1792)))
    return controls


def reported_stem_comparison(freeze, pin, slug, control):
    folder=f'outputs/lanes/c2/jobs/c2-v34-r2-{slug}-stem17-r1/collected/round2-stem/'
    def at(name):
        return subprocess.check_output(['git','show',pin+':'+folder+name],text=True)
    result=json.loads(at('result.json'))
    assert result['status']=='COMPLETE_ROUND2_STEM_COMPARISON' and result['control']==control
    assert (result['freeze_commit'],result['selected_arm'],result['selected_w'])==(
        freeze['freeze_commit'],freeze['arm'],freeze['weight'])
    assert (result['n_sources'],result['n_pairs'],result['draws'],result['seed'])==(17,119,10000,20261120)
    rows=list(csv.DictReader(io.StringIO(at('paired_stems.csv'))))
    assert {(r['model'],r['comparison']) for r in rows}=={
        (m,mode) for m in ('htdemucs','scnet_small','melband_kj') for mode in ('matched_pq','same_w')}
    assert len(rows)==6
    return dict(commit=pin,rows=rows)


def reported_e3_stems(freeze):
    return reported_stem_comparison(freeze,'ab8b713a7a5cdab3a00795ee8f0fec95e2ee805a','frozen-e3','e3')


def reported_vocal_mix_sources(freeze):
    pin = '782362dc65e322ea8ecfa3f3be2cd6249587907e'
    folder = 'outputs/lanes/c2/jobs/c2-v34-r2-vocal-mix-sources17-r1/collected/vocal-mix-sources/'

    def read(filename):
        return subprocess.check_output(['git', 'show', pin + ':' + folder + filename], text=True)

    result = json.loads(read('result.json'))
    assert result['status'] == 'COMPLETE_VOCAL_MIX_SOURCES'
    assert (result['freeze_commit'], result['selected_w']) == (freeze['freeze_commit'], freeze['weight'])
    assert (result['n_sources'], result['n_pairs'], result['draws'], result['seed']) == (17, 119, 10000, 20261120)
    selected = [r for r in csv.DictReader(io.StringIO(read('source_counts.csv')))
                if (r['comparison'], r['outcome']) == ('matched_pq', 'all_five')]
    rows = {r['control']: r for r in selected}
    assert len(selected) == 3 and set(rows) == {'no-prompt', 'no-vocal', 'both'}
    songs = [r for r in csv.DictReader(io.StringIO(read('paired_songs.csv'))) if r['comparison'] == 'matched_pq']
    sources = {r['source_id'] for r in songs}
    assert len(sources) == 17 and len(songs) == 34
    assert {(r['control'], r['source_id']) for r in songs} == {
        (name, sid) for name in ('no-prompt', 'no-vocal') for sid in sources}
    assert all(float(r['target_w']) == freeze['weight'] and int(r['n_variants']) == 7
               and float(r['target_panel_pq']) == result['target_panel_pq'] for r in songs)
    return dict(commit=pin, target_pq=result['target_panel_pq'], rows=rows, songs=songs)


def original_e3_visqol(members,lock):
    direct = OUT/'devfit32_v34'/E3_VISQOL_REF.split('/')[1]
    with (direct/'scores.jsonl').open() as stream:
        rows = e3_visqol_rows(stream,json.loads((direct/'result.json').read_text()),members,lock)
    assert len(rows)==1120
    return rows


def reported_spectral_adjustment(freeze, *, visqol=False):
    if visqol:
        pin,job,metrics = 'd994a64a525977c6ec5a4ca76763e83b13fd0c01','ablations-quality32',('visqol',)
    else:
        pin,job,metrics = '7a31b262e2de12e230d1e0c163d8365d8ba80866','spectral-pq-adjust32',('kl','lsd')
    folder = f'outputs/lanes/c2/jobs/c2-v34-r2-{job}-r1/collected/round2-quality/'
    def read(filename):
        return subprocess.check_output(['git','show',pin+':'+folder+filename],text=True)
    result = json.loads(read('result.json'))
    assert result['status']=='COMPLETE_PAIRED_QUALITY_PROFILE'
    assert (result['freeze_commit'],result['selected_w'])==(freeze['freeze_commit'],freeze['weight'])
    assert (result['seed'],result['draws'])==(20261120,10000)
    rows = [r for r in csv.DictReader(io.StringIO(read('panel_quality.csv')))
            if r['scope']=='FOCUS_union' and r['metric'] in metrics and r['comparison'] in ('same_w','matched_panel_pq')]
    assert len(rows)==4*len(metrics) and {(r['metric'],r['comparison'],r['control']) for r in rows}=={
        (m,mode,name) for m in metrics for mode in ('same_w','matched_panel_pq') for name in ('no-vocal','no-prompt')}
    assert all((r['n_sources'],r['n_pairs'],r['draws'],r['seed'],r['status'])==('28','140','10000','20261120','COMPLETE')
               and float(r['target_w'])==freeze['weight'] for r in rows)
    return dict(commit=pin,rows=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('submit','collect'))
    parser.add_argument('owner')
    parser.add_argument('name')
    check = parser.add_mutually_exclusive_group()
    check.add_argument('--iad-s',action='store_true',help='Check C1-106 against the original IAD-S and correct-X batches')
    check.add_argument('--post',action='store_true',help='Check both C1-110 POST contrasts from the original component records')
    check.add_argument('--dft0',action='store_true',help='Check the six direct w=0.25 contrasts from C1-117')
    check.add_argument('--oracle-vocal',action='store_true',help='Recompute the fixed E(C) vocal pilot requested by C1-119')
    check.add_argument('--practical-vocal',action='store_true',help='Recompute the three E3 vocal recovery ratios at w=0.25 for C1-132')
    check.add_argument('--conditioning',action='store_true',help='Check both matched conditioning controls for C1-121')
    check.add_argument('--conditioning-visqol',action='store_true',help='Check matched ViSQOL for C1-130 and export the measured xband variants for C2-135')
    check.add_argument('--frozen-e3-k4',type=Path,metavar='C2_RESULT',help='Check the two C1-142 FOCUS contrasts against the C2-149 result')
    check.add_argument('--frozen-ablation-k4',metavar='PAIRED_BATCH',
                       help='Recompute the six C1-149 FOCUS contrasts from the original variant batches')
    check.add_argument('--ablation-attributes-k4',metavar='PAIRED_BATCH',
                       help='Recompute the ten C1-150 same-weight attribute-error and raw KL contrasts')
    check.add_argument('--ablation-source-counts-k4',action='store_true',
                       help='Recompute C1-151 per-song signs at the strongest FOCUS crossings for Mel, SNR and LSD')
    check.add_argument('--ablation-vocal-strata',action='store_true',
                       help='Partition the C1-149 FOCUS fidelity effects at the pooled crossings by upstream vocal label')
    check.add_argument('--frozen-vocal-target',action='append',metavar='VOCAL_BATCH',
                       help='Compare the measured C2-147 stems with matched blend. Repeat for partial checkpoints.')
    check.add_argument('--frozen-e3-stems-k4',action='store_true',
                       help='Check C1-153 from full mix PQ and per-variant vocal distances to the clean reference')
    check.add_argument('--ablation-stems-k4',action='store_true',
                       help='Check the twelve C2-166 stem effects and the joint counts on the same resampled sources')
    check.add_argument('--vocal-mix-sources-k4',action='store_true',
                       help='Check C2-171 counts of songs gaining on both mixture and all three stem endpoints at matched PQ')
    check.add_argument('--ablation-types-k4',action='store_true',
                       help='Check the twelve C1-154 locked single-error effects and strongest matched weights from the original PQ/fast batches')
    check.add_argument('--spectral-pq-adjust-k4',action='store_true',
                       help='Check C1-158 paired changes in raw KL and LSD from matching ablation PQ on FOCUS')
    check.add_argument('--visqol-pq-adjust-k4',action='store_true',
                       help='Check C1-160 paired changes in ViSQOL from matching ablation PQ on FOCUS')
    args=parser.parse_args()
    if args.action=='collect':
        if args.visqol_pq_adjust_k4:
            collect(args.owner,args.name,{'frozen_visqol_pq_adjust_k4.csv'},'k4',OUT/'devfit32_v34'/args.name)
            raise SystemExit(0)
        if args.spectral_pq_adjust_k4:
            collect(args.owner,args.name,{'frozen_spectral_pq_adjust_k4.csv'},'k4',OUT/'devfit32_v34'/args.name)
            raise SystemExit(0)
        if args.vocal_mix_sources_k4:
            collect(args.owner,args.name,{'frozen_vocal_mix_source_counts_k4.csv'},'k4',OUT/'devfit32_v34'/args.name)
            raise SystemExit(0)
        if args.ablation_types_k4:
            collect(args.owner,args.name,{'frozen_ablation_types_k4.csv'},'k4',OUT/'devfit32_v34'/args.name)
            raise SystemExit(0)
        if args.ablation_stems_k4:
            collect(args.owner,args.name,{'frozen_ablation_stems_k4.csv','frozen_ablation_stems_joint_k4.csv'},
                    'k4',OUT/'devfit32_v34'/args.name)
            raise SystemExit(0)
        if args.frozen_e3_stems_k4:
            collect(args.owner,args.name,{'frozen_e3_stems_k4.csv'},'k4',OUT/'devfit32_v34'/args.name)
            raise SystemExit(0)
        if args.ablation_source_counts_k4:
            collect(args.owner,args.name,{'frozen_ablation_source_counts.csv'},'k4',OUT/'devfit32_v34'/args.name)
            raise SystemExit(0)
        if args.ablation_attributes_k4:
            collect(args.owner,args.name,{'frozen_ablation_attributes_k4.csv'},'k4',OUT/'devfit32_v34'/args.name)
            raise SystemExit(0)
        if args.ablation_vocal_strata:
            collect(args.owner,args.name,{'ablation_vocal_strata.csv'},'k4',OUT/'devfit32_v34'/args.name)
            raise SystemExit(0)
        if args.frozen_ablation_k4:
            collect(args.owner,args.name,{'frozen_ablation_k4.csv'},'k4',OUT/'devfit32_v34'/args.name)
            raise SystemExit(0)
        if args.frozen_vocal_target:
            collect(args.owner,args.name,{'frozen_vocal_sources.csv','frozen_vocal_paired.csv','frozen_mix_vocal_joint.csv'},
                    'k4',OUT/'devfit32_v34'/args.name)
            raise SystemExit(0)
        if args.conditioning_visqol:
            collect(args.owner,args.name,{'conditioning_visqol_k4.csv','xband_visqol_variants.csv'},
                    'k4',OUT/'devfit32_v34'/args.name)
            raise SystemExit(0)
        table = 'scalar_k4.csv'
        if args.post:table='post_k4.csv'
        if args.iad_s:table='iad_s_k4.csv'
        if args.dft0:table='dft0_k4.csv'
        if args.oracle_vocal:table='oracle_vocal_k4.csv'
        if args.practical_vocal:table='practical_vocal_k4.csv'
        if args.conditioning:table='conditioning_k4.csv'
        if args.frozen_e3_k4:table='frozen_e3_reference_k4.csv'
        collect(args.owner,args.name,{table},'k4',OUT/'devfit32_v34'/args.name)
    else:
        lock,members=cohort()
        original='vanthinhh/sc203-c3-v34-e3-pq-fast32-r2'
        if args.frozen_vocal_target:
            from guard_c3 import guard
            freeze=frozen_round_two_plan(lock)
            arm=freeze['arm']
            request=json.loads(subprocess.check_output(['git','show',freeze['request_commit']+
                ':outputs/lanes/c2/requests/v34_r2_prompt_vocal_devfit32_full.json']))
            refs=list(dict.fromkeys(args.frozen_vocal_target))
            for ref in refs:
                guard(ref.split('/')[0],ref)
                if not ref.split('/')[1].startswith('sc203-c3-v34-vocal-'):
                    parser.error('--frozen-vocal-target takes an original C3 vocal distance batch')
            control='vanthinhh/sc203-c3-v34-hc1-vocal-blend-control17-r1'
            pins={r['row_id']:[r['source_id'],r['arms']['C']['sha256'],r['arms'][arm]['sha256']] for r in request['items']
                  if members[r['row_id']]['vocal_label']=='vocal'}
            assert len(pins)==119 and len({v[0] for v in pins.values()})==17
            spec=dict(frozen_vocal_pair=dict(arm=arm,checkpoint_sha256=freeze['checkpoint'],freeze_commit=freeze['freeze_commit'],
                                             split_lock=lock,pins=pins,control_ref=control,target_refs=refs))
            names=('frozen_vocal_controls_v35','blend_k4_v34','iad_s_k4_v34','scalar_k4_v34',
                   'matched_power_v34','e0_focus_v34','devfit32_tables_v34')
            spec['analysis_files']={n+'.py':Path('src/lanes/c3',n+'.py').read_text() for n in names}
            worker=Path('src/lanes/c3/refresh_devfit32_v34.py')
            kernels=[control,*refs]
        elif args.frozen_e3_stems_k4 or args.ablation_stems_k4 or args.vocal_mix_sources_k4:
            freeze=frozen_round_two_plan(lock)
            stems='vanthinhh/sc203-c3-v34-vocal-hc1-prompt32-r1'
            names=('frozen_vocal_controls_v35','frozen_operating_k4_v35','blend_k4_v34','matched_power_v34',
                   'iad_s_k4_v34','scalar_k4_v34','e0_focus_v34')
            spec=dict(lock=lock,members=members,freeze=freeze,original=original,e3_plan=component_plan_id(original,lock,2240),stems=stems,
                      analysis_files={n+'.py':Path('src/lanes/c3',n+'.py').read_text() for n in names})
            kernels=[original,freeze['batch'],stems]
            if args.ablation_stems_k4 or args.vocal_mix_sources_k4:
                controls = ablation_components(lock)
                ablation_stems = 'cementtttt/sc203-c3-v34-vocal-ablations32-r1'
                kernels.extend([ablation_stems,*(c['ref'] for c in controls)])
            if args.vocal_mix_sources_k4:
                spec['vocal_mix_sources_k4'] = dict(controls=controls, stems=ablation_stems,
                                                     report=reported_vocal_mix_sources(freeze))
            elif args.ablation_stems_k4:
                for control in controls:
                    control['report'] = reported_stem_comparison(freeze,'009a69cff6875fc47fb1884b9eb52fc99b515e60',
                                                                 control['name'],control['name'])
                joint_pin = 'ba0fea59fb668dd28eb3c13253a0565f1cc0d07c'
                joint_folder = 'outputs/lanes/c2/jobs/c2-v34-r2-joint-ablation-stem17-r1/collected/round2-stem/'
                body = subprocess.check_output(['git','show',joint_pin+':'+joint_folder+'result.json'])
                joint = json.loads(body)
                assert joint['status']=='COMPLETE_ROUND2_JOINT_STEM_COMPARISON' and joint['control']=='both'
                assert (joint['freeze_commit'],joint['selected_arm'],joint['selected_w'])==(freeze['freeze_commit'],freeze['arm'],freeze['weight'])
                assert (joint['n_sources'],joint['n_pairs'],joint['draws'],joint['seed'])==(17,119,10000,20261120)
                paired = subprocess.check_output(['git','show',joint_pin+':'+joint_folder+'paired_stems.csv'],text=True)
                joint_rows = [r for r in csv.DictReader(io.StringIO(paired)) if r['reference']=='joint' and r['comparison']=='matched_pq']
                assert len(joint_rows)==3 and len({r['model'] for r in joint_rows})==3
                spec['ablation_stems_k4'] = dict(controls=controls,stems=ablation_stems,joint=joint,joint_rows=joint_rows,joint_commit=joint_pin,
                                                 joint_sha256=hashlib.sha256(body).hexdigest())
            else:
                spec['frozen_e3_stems_k4'] = reported_e3_stems(freeze)
            worker=Path('src/lanes/c3/refresh_devfit32_v34.py')
        elif args.ablation_vocal_strata:
            freeze=frozen_round_two_plan(lock)
            source_ref='cementtttt/sc203-c3-v34-ablations-paired32-r2'
            k4_ref='cementtttt/sc203-c3-v34-hc1-ablations-k4-r1'
            names=('ablation_vocal_strata_v35','e0_focus_v34','iad_s_k4_v34','scalar_k4_v34')
            spec=dict(members=members,ablation_vocal_strata=dict(arm=freeze['arm'],freeze_commit=freeze['freeze_commit'],
                      source_ref=source_ref,k4_ref=k4_ref),
                      analysis_files={n+'.py':Path('src/lanes/c3',n+'.py').read_text() for n in names})
            kernels=[source_ref,k4_ref]
            worker=Path('src/lanes/c3/refresh_devfit32_v34.py')
        elif (args.frozen_ablation_k4 or args.ablation_attributes_k4 or args.ablation_source_counts_k4
              or args.ablation_types_k4 or args.spectral_pq_adjust_k4 or args.visqol_pq_adjust_k4):
            from guard_c3 import guard
            published = args.frozen_ablation_k4 or args.ablation_attributes_k4
            if published:
                guard(published.split('/')[0], published)
            plan = frozen_round_two_plan(lock)
            controls = ablation_components(lock)
            names = ('frozen_operating_k4_v35','blend_k4_v34','matched_power_v34','iad_s_k4_v34','scalar_k4_v34','e0_focus_v34')
            spec = dict(lock=lock,members=members,controls=controls,published=published,
                        analysis_files={n+'.py':Path('src/lanes/c3',n+'.py').read_text() for n in names})
            kernels = [plan['batch'],*(c['ref'] for c in controls)]
            if published:
                kernels.append(published)
            if args.visqol_pq_adjust_k4:
                quality = ['cementtttt/sc203-c3-v34-hc1-prompt-vocal-quality32-r1',
                           *(f"cementtttt/sc203-c3-v34-{c['name']}-quality32-r1" for c in controls)]
                kernels.extend([original,*quality])
                plans = {plan['batch']:plan['plan_id'],original:component_plan_id(original,lock,2240),
                         **{c['ref']:c['plan_id'] for c in controls},**{r:component_plan_id(r,lock,1792) for r in quality}}
                spec.update(rows=spec.pop('members'),data=[],batches=kernels,expected_batch_plans=plans,
                            visqol_adjustment_k4=dict(arm=plan['arm'],checkpoint=plan['checkpoint'],
                                                     freeze_commit=plan['freeze_commit'],report=reported_spectral_adjustment(plan,visqol=True)))
                spec['e3_visqol']=original_e3_visqol(members,lock)
            elif not args.ablation_attributes_k4:
                spec.update(frozen_ablation_k4=plan,original=original,e3_plan=component_plan_id(original,lock,2240))
                kernels.append(original)
                if args.ablation_source_counts_k4:
                    spec['source_count_report']=reported_ablation_source_counts(plan)
                if args.spectral_pq_adjust_k4:
                    spec['spectral_adjustment_report']=reported_spectral_adjustment(plan)
                if args.ablation_types_k4:
                    pin = '5620143f62a9d1845afec9fe7ce766b3247f8d39'
                    file = 'outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-matched-types-r1/ablation_matched_types.csv'
                    body = subprocess.check_output(['git','show',pin+':'+file],text=True)
                    rows = list(csv.DictReader(io.StringIO(body)))
                    assert len(rows)==12 and all(r['scope']=='locked_single' and r['arm']==plan['arm'] for r in rows)
                    assert {(r['label'],r['reference'],r['metric']) for r in rows}=={
                        (label,c['family']+'_AT_MATCHED_PQ',metric) for label in ('dark','comp','volume')
                        for c in controls for metric in ('mel_ssim','mmsnr')}
                    spec['ablation_type_report'] = dict(commit=pin,rows=rows)
            else:
                spec['ablation_attributes_k4']=plan
            worker = Path('src/lanes/c3/refresh_devfit32_v34.py')
        elif args.frozen_e3_k4:
            plan = frozen_round_two_plan(lock)
            report_bytes = args.frozen_e3_k4.read_bytes()
            report = json.loads(report_bytes)
            assert report['status']=='COMPLETE_ROUND2_E3_REFERENCE' and report['selected_arm']==plan['arm']
            assert report['freeze_commit']==plan['freeze_commit'] and report['c3_commit']==plan['published_commit']
            published = report['panels']['FOCUS_union']
            e3 = json.loads((OUT/'devfit32_v34'/original.split('/')[1]/'result.json').read_text())
            assert e3['split_lock']==lock and e3['complete']==e3['requested']==2240
            names = ('frozen_operating_k4_v35','blend_k4_v34','matched_power_v34','iad_s_k4_v34','scalar_k4_v34','e0_focus_v34')
            spec = dict(lock=lock, members=members, original=original, e3_plan=e3['plan_id'],
                        frozen_e3_k4=plan, reported=dict(published['matched_e3'], n_sources=published['n_sources'],
                        n_pairs=published['n_pairs'], seed=report['seed']), e3_grid=report['e3_grid'],
                        report_sha256=hashlib.sha256(report_bytes).hexdigest(),
                        analysis_files={n+'.py':Path('src/lanes/c3',n+'.py').read_text() for n in names})
            kernels = [original,plan['batch']]
            worker = Path('src/lanes/c3/refresh_devfit32_v34.py')
        elif args.conditioning or args.conditioning_visqol:
            pin=('cdf876435ac34d4d74039044a4f42344a5789419' if args.conditioning_visqol
                 else '99b7368dda911b40b8dfe3b4282d0554fe44b66b')
            prefix=pin+':outputs/lanes/c2/'
            if args.conditioning_visqol:
                reported=reported_visqol(pin)
            else:
                reported=[]
                for scope,filename in [('DEV_FIT32','v34_conditioning_joint_pq.csv'),
                                       ('FOCUS_union','v34_focus_conditioning_joint_pq.csv')]:
                    table=subprocess.check_output(['git','show',prefix+filename],text=True)
                    reported.extend(r for r in csv.DictReader(io.StringIO(table))
                                    if r['scope']==scope and r['e3_w']=='0.25' and r['basis']=='paired_source_draws')
                assert len(reported)==4
            raw=subprocess.check_output(['git','show',prefix+'requests/v34_shuffle_devfit32_full.json'])
            donor=json.loads((OUT/'devfit32_v34/sc203-c3-v34-shuffle-donor-r1/result.json').read_text())
            assert hashlib.sha256(raw).hexdigest()==donor['request_sha256'] and donor['split_lock']==lock
            control='cementtttt/sc203-c3-v34-iads-pq-fast32-r1'
            shuffle=('cementtttt/sc203-c3-v34-shuffle32-resume-r1' if args.conditioning_visqol
                     else 'cementtttt/sc203-c3-v34-shuffle32-r1')
            spec=dict(lock=lock,members=members,original=original,control=control,shuffle=shuffle,
                      donor_request_sha256=donor['request_sha256'],reported=reported)
            worker=Path('src/lanes/c3/iad_s_k4_v34.py')
            kernels=[original,control,shuffle]
            if args.conditioning_visqol:
                spec['e3_visqol']=original_e3_visqol(members,lock)
                spec['visqol_control']='cementtttt/sc203-c3-v34-iads-clap-visqol32-r1'
                kernels.append(spec['visqol_control'])
        elif args.practical_vocal:
            published='cementtttt/sc203-c3-v34-vocal-method32-resume-r2'
            pin='9354778c61c431836c958e0e5ac002f11c5c308f'
            req=json.loads(subprocess.check_output(['git','show',pin+':outputs/lanes/c2/requests/v34_e3_iad_devfit32_full.json']))
            assert req['split']=='DEV_FIT' and req['split_lock_sha256']==lock
            arm='IAD_SONIC_w0250'
            items={r['row_id']:dict(source_id=r['source_id'],pins={a:r['arms'][a]['sha256'] for a in ('C',arm)})
                   for r in req['items'] if members[r['row_id']]['vocal_label']=='vocal'}
            assert len(items)==119
            for name in ('latent-fit4-r1','latent-fit-p001-r2'):
                folder=OUT/'jobs'/('c3-v33-'+name)
                for path in folder.glob('collected/c3-v33-latents/items/*/record.json'):
                    row=json.loads(path.read_text())
                    if row['row_id'] not in items:continue
                    item=items[row['row_id']]
                    files={f['name']:f['sha256'] for f in row['files']}
                    assert item['source_id']==row['source_id'] and item['pins']['C']==files['C.flac']
                    assert 'S' not in item['pins']
                    item['pins']['S']=files['S.wav']
            assert all('S' in item['pins'] for item in items.values())
            models=json.loads(Path('src/lanes/c3/eval/separator_pins.json').read_text())['models']
            spec=dict(practical_vocal=published,items=items,models=models)
            worker=Path('src/lanes/c3/scalar_k4_v34.py')
            kernels=[published]
        elif args.oracle_vocal:
            published = 'cementtttt/sc203-c3-v34-vocal-oracle2-resume-r1'
            prior = 'sc203-c3-v34-vocal-panel-r2'
            req = json.loads((OUT/'requests/iad_e2_p001_fast_v33.json').read_text())
            assert req['split']=='DEV_FIT' and req['split_lock_sha256']==lock
            arms = ('C_ORACLE_ROUNDTRIP','IAD_ORACLE_w1000')
            items = {r['row_id']:dict(source_id=r['source_id'],
                                      pins={a:r['arms'][a]['sha256'] for a in ('C',*arms)})
                     for r in req['items'] if members[r['row_id']]['vocal_label']=='vocal'}
            with (OUT/'devfit32_v34'/prior/'distances.jsonl').open() as stream:
                earlier = [r for r in map(json.loads,stream) if r['row_id'] in items and r['arm'] in arms]
            models = json.loads(Path('src/lanes/c3/eval/separator_pins.json').read_text())['models']
            spec = dict(oracle_vocal=published,prior_distances=earlier,models=models,items=items)
            worker = Path('src/lanes/c3/scalar_k4_v34.py')
            kernels = [published]
        elif args.post:
            post = 'vanthinhh/sc203-c3-v34-post4-complements-r1'
            ref = 'vanthinhh/sc203-c3-v33-reference28-full-r3'
            items = {}
            for i in range(1,5):
                request = json.loads((OUT/'requests'/f'v33_post_p{i:03}_full.json').read_text())
                assert request['split'] == 'DEV_FIT' and request['split_lock_sha256'] == lock
                for row in request['items']:
                    key = row['row_id']
                    assert key not in items and row['source_id'] == members[key]['source_id']
                    items[key] = {arm: row['arms'][arm]['sha256'] for arm in ('C','S','POST')}
            assert len(items) == 28
            spec = dict(lock=lock, members={k: members[k] for k in items}, items=items, post=post, reference=ref)
            worker = Path('src/lanes/c3/scalar_k4_v34.py')
            kernels = [post, ref]
        elif args.dft0:
            control='vanthinhh/sc203-c3-v34-dft0-pq-fast32-r1'
            published='vanthinhh/sc203-c3-v34-dft0-e0-scalar32-r1'
            spec=dict(lock=lock,members=members,original=original,dft0=control,published=published)
            worker=Path('src/lanes/c3/scalar_k4_v34.py')
            kernels=[original,control,published]
        elif args.iad_s:
            control='cementtttt/sc203-c3-v34-iads-pq-fast32-r1'
            published='vanthinhh/sc203-c3-v34-e3-iads-scalar32-r1'
            spec=dict(lock=lock,members=members,original=original,control=control,published=published)
            worker=Path('src/lanes/c3/iad_s_k4_v34.py')
            kernels=[original,control,published]
        else:
            published='vanthinhh/sc203-c3-v34-e3-scalar32-r1'
            spec=dict(lock=lock,members=members,reference=original_s(members,lock),original=original,published=published)
            worker=Path('src/lanes/c3/scalar_k4_v34.py')
            kernels=[original,published]
        submit(args.owner,args.name,program(worker,spec,'k4'),kernels,timeout=900)
