"""Local v16 webMUSHRA backend with exact blind-roster validation. Static public root and private receipts stay separate.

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


from listening_schema import validate_session, validate_contract


def handler_for(public, private, contract, collect=False, synthetic=False):
    validate_contract(contract)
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
                validate_session(session, contract, synthetic=synthetic)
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
    parser.add_argument('--contract',type=Path,required=True)
    parser.add_argument('--collect',action='store_true')
    parser.add_argument('--synthetic',action='store_true')
    args=parser.parse_args()
    http.server.ThreadingHTTPServer.request_queue_size=64
    server=http.server.ThreadingHTTPServer(('127.0.0.1',args.port),handler_for(args.public,args.responses,json.loads(args.contract.read_text()),args.collect,args.synthetic))
    print(f'Local listening kit: http://127.0.0.1:{server.server_port}; collection={args.collect}',flush=True)
    server.serve_forever(poll_interval=.5)


if __name__=='__main__':main()
