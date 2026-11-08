"""Normalize consented webMUSHRA sessions using the private condition mapping."""
import argparse
import csv
import json
from pathlib import Path
from listening_server import validate_session


def convert(sessions,mapping):
    trials={row['trial_id']:row for row in mapping['trials']};rows=[];seen=set();flags={}
    for session in sessions:
        meta=validate_session(session);listener=meta['anonymous_id']
        flags.setdefault(listener,{'playback_error':False,'hidden_reference_below90':0,'main_clips':0})
        flags[listener]['playback_error'] |= meta['playback_error']=='yes'
        for trial in session['trials']:
            if trial['id'] not in trials:raise ValueError('Unknown trial ID')
            info=trials[trial['id']]
            if info['role']!='main':continue
            if info['block'] not in session['testId']:raise ValueError('Block does not match manifest')
            flags[listener]['main_clips']+=1
            for response in trial['responses']:
                condition=info['conditions'][response['stimulus']]
                key=(listener,info['source_id'],condition)
                if key in seen:raise ValueError('Duplicate observation across saved sessions')
                seen.add(key)
                if condition=='HiddenReference' and response['score']<90:flags[listener]['hidden_reference_below90']+=1
                rows.append({'anonymous_id':listener,'source_id':info['source_id'],'condition':condition,'score':response['score'],
                    'block':info['block'],'synthetic':False,'elapsed_ms':response['time'],'playback_error':meta['playback_error']})
    for listener,flag in flags.items():
        flag['incomplete']=flag['main_clips']!=24
        flag['primary_exclude']=flag['incomplete'] or flag['playback_error']
        flag['sensitivity_exclude']=flag['hidden_reference_below90']>0.15*flag['main_clips']
        flag['interpretation']='No screening based on preference for Copy or a system ranking'
    return rows,flags


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mapping',type=Path,required=True);parser.add_argument('--sessions',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    sessions=[json.loads(p.read_text()) for p in sorted(args.sessions.glob('*.json'))]
    rows,flags=convert(sessions,json.loads(args.mapping.read_text()));args.output.mkdir()
    for mode in ['all','primary','sensitivity']:
        selected=[r for r in rows if mode=='all' or (not flags[r['anonymous_id']]['primary_exclude'] and (mode=='primary' or not flags[r['anonymous_id']]['sensitivity_exclude']))]
        if not selected:continue
        with (args.output/(mode+'.csv')).open('x',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(selected[0]))
            writer.writeheader()
            writer.writerows(selected)
    with (args.output/'screening.json').open('x') as f:json.dump(flags,f,indent=2)


if __name__=='__main__':main()
