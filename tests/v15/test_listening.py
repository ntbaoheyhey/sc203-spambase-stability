import importlib.util
import json
import threading
import sys
import urllib.error
import urllib.request
from pathlib import Path
import numpy as np
import pytest


def module(name):
    spec=importlib.util.spec_from_file_location(name,Path('scripts/v15')/(name+'.py'))
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result);return result


a=module('listening_analysis');s=module('listening_server')


def session():
    return {'testId':'sc203_v15_block1_vi','uuid':'12345678-1234-1234-1234-123456789012',
        'participant':{'name':['anonymous_id','consent','headphones','hearing','experience','playback_error'],
                       'response':['P001','yes','yes','none','some','no']},
        'trials':[{'type':'mushra','id':'t0123456789abcdef','responses':[{'stimulus':name,'score':75,'time':1200,'comment':''} for name in ['reference','C1','C2','C3','C4','C5']]}]}


def test_anonymous_payload_rejects_identifiers_invalid_scores_and_missing_conditions():
    payload=session();s.validate_session(payload)
    payload['participant']['response'][0]='someone@example.test'
    with pytest.raises(ValueError):s.validate_session(payload)
    for value in [float('nan'),float('inf'),101,-1,True]:
        payload=session();payload['trials'][0]['responses'][0]['score']=value
        with pytest.raises(ValueError):s.validate_session(payload)
    payload=session();payload['trials'][0]['responses'].pop()
    with pytest.raises(ValueError):s.validate_session(payload)


def test_server_saves_idempotently_without_exposing_private_directory(tmp_path):
    public=tmp_path/'public';public.mkdir();private=tmp_path/'private';private.mkdir()
    (private/'secret.txt').write_text('not public');(public/'leak').symlink_to(private/'secret.txt')
    server=s.http.server.ThreadingHTTPServer(('127.0.0.1',0),s.handler_for(public,private,True))
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    url=f'http://127.0.0.1:{server.server_port}'
    try:
        for _ in range(2):
            request=urllib.request.Request(url+'/collect',data=('sessionJSON='+json.dumps(session())).encode(),headers={'Content-Type':'application/x-www-form-urlencoded'})
            with urllib.request.urlopen(request) as response:assert response.status==200 and response.read()==b''
        assert len(list(private.glob('*.json')))==1
        with pytest.raises(urllib.error.HTTPError) as error:urllib.request.urlopen(url+'/leak')
        assert error.value.code==403
    finally:server.shutdown();server.server_close();thread.join()


def test_preview_refuses_collection(tmp_path):
    public=tmp_path/'public';public.mkdir()
    server=s.http.server.ThreadingHTTPServer(('127.0.0.1',0),s.handler_for(public,tmp_path/'private',False))
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        with pytest.raises(urllib.error.HTTPError) as error:
            urllib.request.urlopen(urllib.request.Request(f'http://127.0.0.1:{server.server_port}/collect',data=b'anything'))
        assert error.value.code==409 and not (tmp_path/'private').exists()
    finally:server.shutdown();server.server_close();thread.join()


def test_statistics_preserve_listener_unit_and_sign():
    rows=a.synthetic_rows(n=12,c=8);result=a.analyze(rows,repeats=100)
    assert result[0]['listeners']==12 and result[0]['sources']==8
    assert result[0]['mean_difference']>4 and result[0]['two_way_ci95'][0]>0
    assert result[0]['holm_p']<.05
    assert result[1]['mean_difference']<-4 and result[2]['mean_difference']<-4
    with pytest.raises(ValueError):a.analyze(rows[:-1],repeats=2)
    with pytest.raises(ValueError):a.analyze(rows+[rows[0]],repeats=2)


def test_zero_differences_and_holm_reference():
    rows=a.synthetic_rows(n=5,c=4)
    for row in rows:row['score']=50
    assert all(r['holm_p']==1 and r['two_way_ci95']==[0.,0.] for r in a.analyze(rows,repeats=20))
    assert np.allclose(a.holm([.01,.04,.03]),[.03,.06,.06])
    assert a.crossed_variance(np.zeros((5,4)))=={'listener':0.,'source':0.,'interaction':0.}


def test_source_variation_does_not_disappear_with_more_listeners():
    source=np.array([-4.,0.,4.,8.])[None,:]
    for n in [5,50]:
        d=np.repeat(source,n,axis=0);v=a.crossed_variance(d)
        assert v['listener']==0 and v['interaction']==0
        assert v['source']==pytest.approx(np.var(source,ddof=1))
    components={'listener':1.,'source':1.,'interaction':4.}
    null=a.simulated_power(components,12,8,repeats=40,effect=0)
    alternative=a.simulated_power(components,12,8,repeats=40,effect=5)
    assert null['power']<.2 and alternative['power']>.8


def test_importer_keeps_screening_separate_from_preference(tmp_path,monkeypatch):
    monkeypatch.syspath_prepend(str(Path('scripts/v15').resolve()))
    imp=module('listening_import')
    payload=session()
    mapping={'trials':[{'trial_id':payload['trials'][0]['id'],'source_id':'source-1',
        'role':'main','block':'block1','conditions':dict(zip(
        ['reference','C1','C2','C3','C4','C5'],
        ['HiddenReference','LowAnchor','Copy','SonicMaster','FixedBlend','Loudness_DSP']))}]}
    rows,flags=imp.convert([payload],mapping)
    assert len(rows)==6 and flags['P001']['primary_exclude']
    assert flags['P001']['hidden_reference_below90']==1
    assert all(not r['synthetic'] for r in rows)
    with pytest.raises(ValueError):imp.convert([payload,payload],mapping)
    sessions=tmp_path/'sessions';sessions.mkdir()
    (sessions/'one.json').write_text(json.dumps(payload))
    mp=tmp_path/'mapping.json';mp.write_text(json.dumps(mapping))
    target=tmp_path/'imported'
    monkeypatch.setattr(sys,'argv',['listening_import','--sessions',str(sessions),'--mapping',str(mp),'--output',str(target)])
    imp.main()
    assert (target/'all.csv').exists() and not (target/'primary.csv').exists()
