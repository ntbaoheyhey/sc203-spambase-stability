"""Synthetic controls for v16 condition mapping and supplementary missingness."""
from common import *
from copy import deepcopy
from listening_schema import validate_session, normalize, validate_contract


def fixtures():
    conditions = dict(zip(['reference', 'C1', 'C2', 'C3', 'C4', 'C5', 'C6'],
        ['HiddenReference', 'B1-0', 'Copy', 'SonicMaster', 'FixedBlend', 'LowAnchor', 'Loudness_DSP']))
    trials = [dict(trial_id='t'+f'{i:016x}', source_id='SYNTH'+str(i),
        block=block, role='main' if block=='block1' else block,
        official_split='test' if block=='exploratory' else 'train', conditions=conditions)
        for i, block in enumerate(['block1', 'training', 'exploratory'], 1)]
    contract = dict(version=16, trials=trials)
    meta = dict(anonymous_id='P001', consent='yes', headphones='yes',
                hearing='none', experience='some', playback_error='no')
    sessions=[]
    for i, trial in enumerate(trials):
        sessions.append(dict(testId='sc203_v16_'+trial['block']+'_vi',
            uuid=f'00000000-0000-4000-8000-{i:012x}', synthetic=True,
            participant=dict(name=list(meta), response=list(meta.values())),
            trials=[dict(type='mushra', id=trial['trial_id'], responses=[
                dict(stimulus=code, score=75, time=12000, supplementary=dict(
                    voice_artifacts=dict(status='not_present', score=None),
                    transient_sharpness=dict(status='rated', score=65)))
                for code in conditions])]))
    return contract,sessions


def main():
    ctx=launch('listening-schema-controls',__file__,parameters=dict(
        split='synthetic',human_sessions=0,real_audio_rendered=False))
    dest=OUT/'listening-schema-controls';dest.mkdir()
    contract,sessions=fixtures();checks=[]
    def check(name,passed):checks.append(dict(name=name,passed=bool(passed)))
    put(dest/'intent.json',dict(utc=now(),implementation=artifact('scripts/v16/listening_schema.py'),
        parameters=ctx['parameters']))
    rows=normalize(sessions,contract,synthetic=True)
    check('all_three_roles_kept',set(r['role'] for r in rows)=={'main','training','exploratory'})
    check('all_endpoints_kept',len(rows)==63)
    check('missing_voice_never_becomes_zero',all(r['score'] is None for r in rows if r['endpoint']=='voice_artifacts'))
    check('blind_B1_mapping',sum(r['condition']=='B1-0' for r in rows)==9)
    check('direction_of_errors',all(not r['higher_is_better'] for r in rows if r['endpoint']=='voice_artifacts'))
    check('direction_of_sharpness',all(r['higher_is_better'] for r in rows if r['endpoint']=='transient_sharpness'))
    for language in ['vi','en']:
        s=deepcopy(sessions[0]);s['testId']='sc203_v16_block1_'+language
        check('language_'+language,validate_session(s,contract,synthetic=True)['language']==language)
    for kind in ['missing_question','unknown_status','NA_as_zero','rating_nan','bool_score',
        'duplicate_condition','unknown_trial','wrong_block','duplicate_trial','wrong_roster',
        'invalid_background','human_mixing','invalid_UUID','negative_time']:
        s=deepcopy(sessions[0]);response=s['trials'][0]['responses'][0]
        if kind=='missing_question':response['supplementary'].pop('voice_artifacts')
        elif kind=='unknown_status':response['supplementary']['voice_artifacts']['status']='skip'
        elif kind=='NA_as_zero':response['supplementary']['voice_artifacts']['score']=0
        elif kind=='rating_nan':response['supplementary']['transient_sharpness']['score']=float('nan')
        elif kind=='bool_score':response['score']=True
        elif kind=='duplicate_condition':s['trials'][0]['responses'][1]['stimulus']='reference'
        elif kind=='unknown_trial':s['trials'][0]['id']='tffffffffffffffff'
        elif kind=='wrong_block':s['testId']='sc203_v16_training_vi'
        elif kind=='duplicate_trial':s['trials']*=2
        elif kind=='wrong_roster':s['trials'][0]['responses'].pop()
        elif kind=='invalid_background':s['participant']['response'][s['participant']['name'].index('hearing')]='yes'
        elif kind=='human_mixing':s['synthetic']=False
        elif kind=='invalid_UUID':s['uuid']='-'*36
        elif kind=='negative_time':response['time']=-1
        try:validate_session(s,contract,synthetic=True);ok=False
        except ValueError:ok=True
        check(kind+'_rejected',ok)
    duplicate=deepcopy(sessions[0]);duplicate['uuid']='00000000-0000-4000-8000-999999999999'
    try:normalize([sessions[0],duplicate],contract,synthetic=True);ok=False
    except ValueError:ok=True
    check('repeated_listener_observations_rejected',ok)
    shuffled=deepcopy(sessions[0]);shuffled['trials'][0]['responses'].reverse()
    a=normalize([sessions[0]],contract,synthetic=True);b=normalize([shuffled],contract,synthetic=True)
    key=lambda r:(r['condition'],r['endpoint'])
    check('randomized_presentation_preserves_mapping',sorted(a,key=key)==sorted(b,key=key))
    bad=deepcopy(contract);bad['trials'][0]['official_split']='test'
    try:validate_contract(bad);ok=False
    except ValueError:ok=True
    check('main_test_split_rejected',ok)
    result=dict(utc=now(),status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
        checks=checks,total=len(checks),passed=sum(c['passed'] for c in checks),
        synthetic=True,human_sessions=0,delivery_status='NOT_READY_NO_B1_AUDIO')
    put(dest/'result.json',result)
    record(ctx,'v16_listening_schema_controls',[dest/'intent.json',dest/'result.json'],
        status=result['status'],split='synthetic')
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}))
    assert result['status']=='PASS'


if __name__=='__main__':main()
