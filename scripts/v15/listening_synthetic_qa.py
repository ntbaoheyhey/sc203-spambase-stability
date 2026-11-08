"""Exercise the listening pipeline with synthetic data only; no participant data."""
from common import *
import csv
import importlib.util
import numpy as np
import listening_analysis as analysis
import listening_import as importer
import listening_server as server


def main():
    ctx=launch('listening-synthetic-qa','scripts/v15/listening_synthetic_qa.py',device='local-qa')
    dest=OUT/'listening/synthetic-qa';dest.mkdir()
    rows=analysis.synthetic_rows()
    with (dest/'synthetic.csv').open('x',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    result=analysis.analyze(rows)
    assert all(r['listeners']==12 and r['sources']==24 for r in result)
    assert result[0]['mean_difference']>4 and result[0]['holm_p']<.05
    assert result[1]['mean_difference']<-4 and result[2]['mean_difference']<-4
    put(dest/'synthetic-analysis.json',{'synthetic':True,'human_results':False,'analysis':result})
    assumptions=[{'listener':4.,'source':9.,'interaction':25.},
        {'listener':25.,'source':25.,'interaction':100.},
        {'listener':25.,'source':400.,'interaction':100.}]
    sensitivity=[analysis.simulated_power(v,n,repeats=2000) for v in assumptions for n in [12,24,36,60,120]]
    put(dest/'power-sensitivity.json',{'synthetic':True,'components_are_assumptions':True,
        'N_locked':False,'results':sensitivity,'warning':'Not power of the final Wilcoxon test or human estimates; source variance can cap power.'})
    mapping={'trials':[]};sessions=[]
    names=['HiddenReference','LowAnchor','Copy','SonicMaster','FixedBlend','Loudness_DSP']
    labels=['reference','C1','C2','C3','C4','C5']
    for j in range(24):
        mapping['trials'].append({'trial_id':f't{j:016x}','source_id':f'SYNTH{j+1:03d}',
            'role':'main','block':'block1' if j<12 else 'block2','conditions':dict(zip(labels,names))})
    for i in range(5):
        for block in ['block1','block2']:
            session={'testId':'sc203_v15_'+block+'_vi','uuid':f'12345678-1234-1234-1234-{i*2+(block=="block2"):012d}',
                'participant':{'name':['anonymous_id','consent','headphones','hearing','experience','playback_error'],
                    'response':[f'P{i+1:03d}','yes','yes','none','some','no']},'trials':[]}
            for m in mapping['trials']:
                if m['block']!=block:continue
                session['trials'].append({'type':'mushra','id':m['trial_id'],
                    'responses':[{'stimulus':label,'score':100 if label=='reference' else 50,
                        'time':12000,'comment':''} for label in labels]})
            server.validate_session(session);sessions.append(session)
    normalized,flags=importer.convert(sessions,mapping)
    assert len(normalized)==5*24*6 and all(not f['primary_exclude'] for f in flags.values())
    for row in normalized:row['synthetic']=True
    assert all(r['mean_difference']==0 and r['holm_p']==1 for r in analysis.analyze(normalized,repeats=100))
    put(dest/'synthetic-import-check.json',{'synthetic':True,'sessions':len(sessions),'ratings':len(normalized),
        'flags':flags,'zero_difference_test':'PASS','actual_responses_written':False})
    put(dest/'result.json',{'utc':now(),'status':'PASS','synthetic_only':True,'human_responses':0,'N_locked':False,
        'artifacts':[artifact(p) for p in sorted(dest.iterdir()) if p.is_file()]})
    record(ctx,'v15_listening_synthetic_qa',[dest/'result.json'])


if __name__=='__main__':main()
