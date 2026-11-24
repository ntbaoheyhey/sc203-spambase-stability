"""Synthetic HTTP roundtrip for v16; never collects human sessions."""
import copy
import http.client
import http.server
import json
from pathlib import Path
import tempfile
import threading
import unittest
from listening_server import handler_for
from test_listening_schema import fixtures


class ServerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.public=self.root/'public';self.public.mkdir()
        (self.public/'index.html').write_text('synthetic player')
        self.contract,self.sessions=fixtures()
        self.session=copy.deepcopy(self.sessions[0])

    def tearDown(self):
        if hasattr(self,'server'):
            self.server.shutdown();self.server.server_close();self.thread.join()
        self.tmp.cleanup()

    def start(self,collect=True):
        self.server=http.server.ThreadingHTTPServer(('127.0.0.1',0),handler_for(
            self.public,self.root/'responses',self.contract,collect,synthetic=True))
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()

    def request(self,method,path,body=None):
        c=http.client.HTTPConnection('127.0.0.1',self.server.server_port)
        c.request(method,path,body=body);r=c.getresponse();status=r.status;r.read();c.close();return status

    def send(self,s):return self.request('POST','/collect','sessionJSON='+json.dumps(s))

    def test_complete_blind_roster_roundtrip_and_idempotent(self):
        self.start();self.assertEqual(self.send(self.session),200)
        self.assertEqual(self.send(self.session),200)
        saved=list((self.root/'responses').glob('*.json'));self.assertEqual(len(saved),1)
        self.assertEqual(json.loads(saved[0].read_text()),self.session)
        self.session['trials'][0]['responses'][0]['score']=1
        self.assertEqual(self.send(self.session),400)

    def test_preview_never_creates_response(self):
        self.start(False);self.assertEqual(self.send(self.session),409)
        self.assertFalse((self.root/'responses').exists())

    def test_missing_new_question_or_wrong_roster_refused(self):
        self.start()
        for change in ('missing_question','unknown_condition','wrong_block','wrong_uuid','human_payload'):
            with self.subTest(change=change):
                s=copy.deepcopy(self.session)
                if change=='missing_question':del s['trials'][0]['responses'][0]['supplementary']
                if change=='unknown_condition':s['trials'][0]['responses'][0]['stimulus']='B1-0'
                if change=='wrong_block':s['testId']='sc203_v16_exploratory_vi'
                if change=='wrong_uuid':s['uuid']='bad'
                if change=='human_payload':s['synthetic']=False
                self.assertEqual(self.send(s),400)
        self.assertFalse((self.root/'responses').exists())

    def test_private_mapping_and_traversal_not_served(self):
        self.start();(self.root/'mapping.json').write_text('private')
        self.assertEqual(self.request('GET','/index.html'),200)
        self.assertEqual(self.request('GET','/mapping.json'),404)
        self.assertEqual(self.request('GET','/%2e%2e/mapping.json'),403)


if __name__=='__main__':unittest.main()
