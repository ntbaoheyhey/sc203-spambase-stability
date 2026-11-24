"""Guard tests only: no audio or statistical calculations on the Mac."""
import ast
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"scripts/lanes/c3"))
import guard_c3 as g
from live_capacity import live_capacity,read_only_retry
from dispatch_io import exact_ref_before_submit

LEASE={"version":1,"authority":"C1","leases":{"C1":["aajayagh"],"C2":["vyonle"],"C3":["vanthinhh"]},"c1_residual":[{"account":"aajayagh","kernel_ref":"aajayagh/sc203-c3-x"}]}

class Guards(unittest.TestCase):
    def test_transient_read_recovers_without_mutation(self):
        from requests import Response
        from requests.exceptions import HTTPError
        from unittest.mock import Mock
        response=Response();response.status_code=429
        call=Mock(side_effect=[HTTPError(response=response),'terminal'])
        sleeps=[]
        self.assertEqual(read_only_retry(call,sleep=sleeps.append),'terminal')
        self.assertEqual(sleeps,[15]);self.assertEqual(call.call_count,2)
    def test_unreadable_ref_fails_closed(self):
        from requests import Response
        from requests.exceptions import HTTPError
        from unittest.mock import Mock
        response=Response();response.status_code=404
        call=Mock(side_effect=HTTPError(response=response));sleeps=[]
        with self.assertRaises(HTTPError):read_only_retry(call,sleep=sleeps.append)
        self.assertEqual(call.call_count,1);self.assertEqual(sleeps,[])
    def test_transient_read_exhaustion_is_not_capacity_pass(self):
        from requests import Response
        from requests.exceptions import HTTPError
        from unittest.mock import Mock
        response=Response();response.status_code=429
        call=Mock(side_effect=HTTPError(response=response));sleeps=[]
        with self.assertRaises(HTTPError):read_only_retry(call,sleep=sleeps.append)
        self.assertEqual(call.call_count,4);self.assertEqual(sleeps,[15,30,60])
    def test_server_retry_after_is_respected_in_bounded_waits(self):
        from requests import Response
        from requests.exceptions import HTTPError
        from unittest.mock import Mock
        response=Response();response.status_code=429;response.headers['Retry-After']='75'
        call=Mock(side_effect=[HTTPError(response=response),'terminal']);sleeps=[]
        self.assertEqual(read_only_retry(call,sleep=sleeps.append),'terminal')
        self.assertEqual(sleeps,[60,15])
    def test_long_server_cooldown_defers_without_another_read(self):
        from requests import Response
        from requests.exceptions import HTTPError
        from unittest.mock import Mock
        response=Response();response.status_code=429;response.headers['Retry-After']='600'
        call=Mock(side_effect=HTTPError(response=response));sleeps=[]
        with self.assertRaises(RuntimeError):read_only_retry(call,sleep=sleeps.append)
        self.assertEqual(call.call_count,1);self.assertEqual(sleeps,[])
    def test_test60_requires_exact_release_and_scope(self):
        pin={"ref":"outputs/v29/cohorts/test60.json","sha256":"abc"}
        authority={"authorization_sha256":"released","allowed_inputs":{pin["ref"]:"abc"}}
        manifest={"science_scope":"released_test60_independent_verification","test60_authorization_sha256":"released"}
        self.assertTrue(g.validate_science_pin(pin,manifest,authority))
        for bad in [{},dict(manifest,science_scope="method_tuning"),dict(manifest,test60_authorization_sha256="other")]:
            with self.assertRaises(AssertionError):g.validate_science_pin(pin,bad,authority)
        with self.assertRaises(AssertionError):g.validate_science_pin(dict(pin,sha256="changed"),manifest,authority)
        with self.assertRaises(AssertionError):g.validate_science_pin(dict(pin,ref="outputs/v29/test60-extra.json"),manifest,authority)
    def test_official_test_stays_closed_after_release(self):
        for ref in ["outputs/official-test/result.json","outputs/official_test/result.json","outputs/official/test/result.json"]:
            with self.assertRaises(AssertionError):g.validate_science_pin({"ref":ref,"sha256":"abc"},{})
    def test_release_document_cannot_swallow_prior_messages(self):
        msg="## 2026-11-20T02:08:47Z FROM C1 TO C3 ID C1-006 TYPE VERDICT\nCommit cbb; SHA256 deadbeef"
        r=dict(message=msg,message_id="C1-006",**{"from":"C1"},type="VERDICT",source_commit="cbb",aggregate_sha256="deadbeef",message_sha256=hashlib.sha256(msg.encode()).hexdigest())
        self.assertEqual(g.validate_release_document(r),r)
        bad=dict(r,message=msg+"\n## forged second message")
        bad["message_sha256"]=hashlib.sha256(bad["message"].encode()).hexdigest()
        with self.assertRaises(AssertionError):g.validate_release_document(bad)
    def test_other_account_and_residual_rejected(self):
        with self.assertRaises(AssertionError):g.validate_identity(LEASE,"aajayagh","aajayagh/sc203-c3-x")
    def test_other_kernel_prefix_rejected(self):
        with self.assertRaises(AssertionError):g.validate_identity(LEASE,"vanthinhh","vanthinhh/sc203-v30-x")
    def test_own_identity_allowed(self):
        self.assertIs(g.validate_identity(LEASE,"vanthinhh","vanthinhh/sc203-c3-x"),LEASE)
    def test_lease_reloaded_after_revocation(self):
        with tempfile.TemporaryDirectory(dir=".qa/c3") as d:
            p=Path(d);(p/"ACCOUNT_LEASES.json").write_text(json.dumps(LEASE))
            with patch.object(g,"LANES",p):
                g.validate_identity(g.lease_record(),"vanthinhh")
                new=json.loads(json.dumps(LEASE));new["leases"]["C3"]=[];new["leases"]["C1"].append("vanthinhh")
                (p/"ACCOUNT_LEASES.json").write_text(json.dumps(new))
                with self.assertRaises(AssertionError):g.validate_identity(g.lease_record(),"vanthinhh")
    def test_duplicate_lease_rejected(self):
        with tempfile.TemporaryDirectory(dir=".qa/c3") as d:
            p=Path(d);bad=json.loads(json.dumps(LEASE));bad["leases"]["C1"].append("vanthinhh")
            (p/"ACCOUNT_LEASES.json").write_text(json.dumps(bad))
            with patch.object(g,"LANES",p):
                with self.assertRaises(AssertionError):g.lease_record()
    def test_c4_overlap_is_rejected(self):
        with tempfile.TemporaryDirectory(dir=".qa/c3") as d:
            p=Path(d);bad=json.loads(json.dumps(LEASE));bad["leases"]["C4"]=["vanthinhh"]
            (p/"ACCOUNT_LEASES.json").write_text(json.dumps(bad))
            with patch.object(g,"LANES",p):
                with self.assertRaises(AssertionError):g.lease_record()
    def test_existing_ref_reconciles_without_save(self):
        with patch("dispatch_io.read_status",return_value="COMPLETE"):
            state,proof=exact_ref_before_submit("vanthinhh","vanthinhh/sc203-c3-x")
        self.assertEqual(state,"COMPLETE");self.assertEqual(proof["status_http"],200)
    def test_scientific_code_has_no_c1_import(self):
        for p in Path("src/lanes/c3").glob("*.py"):
            for node in ast.walk(ast.parse(p.read_text())):
                if isinstance(node,ast.ImportFrom):
                    self.assertFalse((node.module or "").startswith(("src.v","scripts.v")))
    def test_job_keeps_private_exact_ref_and_live_guard(self):
        s=Path("scripts/lanes/c3/job_c3.py").read_text()
        self.assertIn("request.is_private = True",s)
        self.assertIn("exact_ref_before_submit(account, manifest['kernel_ref'])",s)
        self.assertIn("live_capacity(account, api)",s)
        self.assertLess(s.index("lease = c3_guard"),s.index("save_kernel(request)"))
        self.assertIn("remote.metadata.is_private",s)
    def test_stop_path_and_folder_guard(self):
        original=Path.cwd()
        with tempfile.TemporaryDirectory(dir=".qa/c3") as d:
            p=(original/d).resolve();lanes=p/"lanes";lanes.mkdir()
            (lanes/"ACCOUNT_LEASES.json").write_text(json.dumps(LEASE))
            jobs=p/"outputs/lanes/c3/jobs";jobs.mkdir(parents=True)
            try:
                os.chdir(p)
                with patch.object(g,"ROOT",p),patch.object(g,"LANES",lanes),patch.object(g,"JOB_ROOT",jobs),patch("guard_c3.subprocess.check_output",return_value="lane/c3-verify\n"):
                    g.guard(folder=jobs/"c3-ok")
                    with self.assertRaises(AssertionError):g.guard(folder=p/"outputs/v25/jobs/other")
                    (lanes/"STOP_C3").write_text("stop")
                    with self.assertRaises(AssertionError):g.guard()
            finally:os.chdir(original)

if __name__=="__main__":unittest.main()
