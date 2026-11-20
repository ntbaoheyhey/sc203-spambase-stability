"""Guard tests only: no audio or statistical calculations on the Mac."""
import ast
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"scripts/lanes/c3"))
import guard_c3 as g
from live_capacity import live_capacity
from dispatch_io import exact_ref_before_submit

LEASE={"version":1,"authority":"C1","leases":{"C1":["aajayagh"],"C2":["vyonle"],"C3":["vanthinhh"]},"c1_residual":[{"account":"aajayagh","kernel_ref":"aajayagh/sc203-c3-x"}]}

class Guards(unittest.TestCase):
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
