"""Local webMUSHRA backend. Static public root and private receipts stay separate.

Preview is the default; collection must be enabled by the pilot operator.
No network upload, authentication, telemetry, or participant identifiers.
"""
import argparse
import functools
import hashlib
import http.server
import json
import math
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit


FIELDS = {'anonymous_id', 'consent', 'headphones', 'hearing', 'experience', 'playback_error'}


def validate_session(session):
    if not isinstance(session, dict):
        raise ValueError('Session must be an object')
    if not re.fullmatch(r'sc203_v15_(?:training|block[12])_(?:vi|en)', str(session.get('testId',''))):
        raise ValueError('Unknown experiment')
    if not re.fullmatch(r'[0-9a-fA-F-]{36}', str(session.get('uuid',''))):
        raise ValueError('Invalid session UUID')
    participant = session.get('participant', {})
    names, values = participant.get('name', []), participant.get('response', [])
    if len(names) != len(values) or len(names) != len(set(names)) or set(names) != FIELDS:
        raise ValueError('Participant fields do not match the anonymous schema')
    meta = dict(zip(names, values))
    if not re.fullmatch(r'P[0-9]{3}', str(meta['anonymous_id'])):
        raise ValueError('Use the assigned code P001, never a name or email')
    if meta['consent'] != 'yes' or meta['headphones'] != 'yes':
        raise ValueError('Consent and headphone confirmation are required')
    for key in ['hearing','experience','playback_error']:
        if meta[key] not in {'none','some','prefer_not','no','yes'}:
            raise ValueError('Invalid categorical response')
    trials = session.get('trials', [])
    if not isinstance(trials, list) or not 1 <= len(trials) <= 26:
        raise ValueError('Invalid trial count')
    seen = set()
    for trial in trials:
        if trial.get('type') != 'mushra' or not re.fullmatch(r't[0-9a-f]{16}', str(trial.get('id',''))):
            raise ValueError('Unexpected trial')
        if trial['id'] in seen:
            raise ValueError('Duplicate trial')
        seen.add(trial['id'])
        responses = trial.get('responses', [])
        if len(responses) != 6:
            raise ValueError('Exactly six conditions required')
        stimuli = set()
        for response in responses:
            stimulus = response.get('stimulus')
            if stimulus not in {'reference','C1','C2','C3','C4','C5'} or stimulus in stimuli:
                raise ValueError('Missing or duplicate condition')
            stimuli.add(stimulus)
            score = response.get('score')
            if isinstance(score,bool) or not isinstance(score,(int,float)) or not math.isfinite(score) or not 0<=score<=100:
                raise ValueError('Scores must be finite and between zero and 100')
            if response.get('comment') not in (None,''):
                raise ValueError('Free-text comments are disabled to avoid identifiers')
            elapsed=response.get('time',0)
            if not isinstance(elapsed,(int,float)) or not math.isfinite(elapsed) or elapsed<0:
                raise ValueError('Invalid elapsed time')
    return meta


def handler_for(public, private, collect=False):
    public, private = Path(public).resolve(), Path(private).resolve()
    if public == private or public in private.parents:
        raise ValueError('Private responses must be outside the public root')

    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self,*args,**kwargs):
            super().__init__(*args,directory=str(public),**kwargs)

        def log_message(self,*args):
            pass  # do not log client addresses or form data

        def do_GET(self):
            target=(public/unquote(urlsplit(self.path).path).lstrip('/')).resolve()
            if target!=public and public not in target.parents:
                self.send_error(403); return
            if any(part.startswith('.') for part in target.relative_to(public).parts):
                self.send_error(403); return
            super().do_GET()

        def do_POST(self):
            if self.path != '/collect':
                self.send_error(404); return
            if not collect:
                self.send_error(409,'Preview only; operator must enable collection'); return
            try:
                size=int(self.headers.get('Content-Length','0'))
                if not 0<size<=1000000: raise ValueError('Invalid request size')
                data=self.rfile.read(size).decode('utf-8')
                # Upstream webMUSHRA sends an unescaped JSON value after this prefix.
                if not data.startswith('sessionJSON='): raise ValueError('Missing sessionJSON')
                session=json.loads(data[len('sessionJSON='):])
                validate_session(session)
                private.mkdir(parents=True,exist_ok=True)
                path=private/(session['testId']+'-'+session['uuid']+'.json')
                encoded=(json.dumps(session,ensure_ascii=False,sort_keys=True,allow_nan=False)+'\n').encode()
                if path.exists():
                    if path.read_bytes()!=encoded: raise ValueError('Session already saved with different content')
                else:
                    with path.open('xb') as stream: stream.write(encoded)
                self.send_response(200);self.send_header('Content-Length','0');self.end_headers()
            except (ValueError,KeyError,TypeError,UnicodeError):
                self.send_error(400,'Invalid anonymous listening data')

    return Handler


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--public',type=Path,required=True)
    parser.add_argument('--responses',type=Path,required=True)
    parser.add_argument('--port',type=int,default=8765)
    parser.add_argument('--collect',action='store_true')
    args=parser.parse_args()
    server=http.server.ThreadingHTTPServer(('127.0.0.1',args.port),handler_for(args.public,args.responses,args.collect))
    print(f'Local listening kit: http://127.0.0.1:{server.server_port}; collection={args.collect}',flush=True)
    server.serve_forever(poll_interval=.5)


if __name__=='__main__':main()
