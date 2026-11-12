"""Prepare a bounded exact-path metadata locator and Kaggle-only contracts."""
from pathlib import Path
import json
import shutil
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, reenter, sha, utc
from pack_job import BASE, pack

documents = reenter()
dest = BASE.parent / 'v23/exact-mount-contract-preparation-v1'
assert not dest.exists()
progress('PRE-STEP v23/exact mount contracts: authority=W.6/5e/fix-1; duplicate check=new bounded metadata implementation, original direct probe and gate jobs preserved; account=cementtttt/CPU/GPU=0 planned, no submission. Static evidence: the inherited scoped resolver still recursively scans the original notebook. This is a potential latency source, not a proven remote hang. Prepare no-traversal path/hash contracts with synthetic metadata only; no scientific execution on Mac.')
dest.mkdir(parents=True)
module = dest/'pareto_exact_mount.py'
module.write_text('''"""Exact original notebook metadata binding, without directory traversal."""
import hashlib
from pathlib import Path
import re
import stat


def exact_report(input_root, owner_ref, report_directory, expected_sha256, *, max_bytes=25_000_000):
    if not isinstance(owner_ref, str) or not re.fullmatch(r'[A-Za-z0-9_-]+/[A-Za-z0-9_-]+', owner_ref):
        raise ValueError('Invalid original notebook identity')
    if report_directory not in ('blend-parallel-render', 'fgd-f0-rendered', 'dft-f0-rendered'):
        raise ValueError('Unexpected original report directory')
    if not isinstance(expected_sha256, str) or not re.fullmatch(r'[a-f0-9]{64}', expected_sha256):
        raise ValueError('Invalid original report SHA256')
    if not isinstance(max_bytes, int) or isinstance(max_bytes, bool) or max_bytes <= 0:
        raise ValueError('Invalid metadata size bound')
    base = Path(input_root)
    result = base/'notebooks'/owner_ref/report_directory/'result.json'
    current = base
    if current.is_symlink():
        raise ValueError('Symlink in mounted input root')
    for part in result.relative_to(base).parts:
        current /= part
        if current.is_symlink():
            raise ValueError('Symlink in original notebook path')
    try:
        metadata = result.stat()
        if not stat.S_ISREG(metadata.st_mode) or not 0 < metadata.st_size <= max_bytes:
            raise ValueError('Original report size or file type differs')
        with result.open('rb') as stream:
            raw = stream.read(max_bytes + 1)
    except OSError as exc:
        raise ValueError('Original report unavailable') from exc
    if len(raw) != metadata.st_size or hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError('Original report hash or size differs')
    return result
''')
tests=dest/'test_pareto_exact_mount.py'
tests.write_text('''import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from pareto_exact_mount import exact_report

class Contracts(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.owner='owner/original'
        self.name='blend-parallel-render'
        self.p=self.root/'notebooks'/self.owner/self.name/'result.json'
        self.p.parent.mkdir(parents=True)
        self.data=b'{"status":"original"}'
        self.p.write_bytes(self.data)
        self.digest=hashlib.sha256(self.data).hexdigest()
    def locate(self,**kw):
        return exact_report(self.root,self.owner,self.name,self.digest,**kw)
    def test_exact_owner_without_traversal(self):
        echo=self.root/'notebooks'/'planner'/'echo'/self.name/'result.json'
        echo.parent.mkdir(parents=True); echo.write_bytes(self.data)
        with patch.object(Path,'rglob',side_effect=AssertionError('Unrelated tree traversed')), patch.object(Path,'glob',side_effect=AssertionError('Unrelated tree traversed')):
            self.assertEqual(self.locate(),self.p)
    def test_changed_original_does_not_use_echo(self):
        echo=self.root/'notebooks'/'planner'/'echo'/self.name/'result.json'
        echo.parent.mkdir(parents=True); echo.write_bytes(self.data)
        self.p.write_bytes(b'changed')
        with self.assertRaises(ValueError): self.locate()
    def test_invalid_identity_or_path(self):
        for owner in ('../original','owner/../original','/owner/original','owner'):
            with self.assertRaises(ValueError): exact_report(self.root,owner,self.name,self.digest)
        with self.assertRaises(ValueError): exact_report(self.root,self.owner,'../report',self.digest)
        with self.assertRaises(ValueError): exact_report(self.root,self.owner,self.name,'not-a-hash')
    def test_report_symlink_refused(self):
        target=self.root/'echo.json';target.write_bytes(self.data)
        self.p.unlink();self.p.symlink_to(target)
        with self.assertRaises(ValueError):self.locate()
    def test_parent_symlink_refused(self):
        old=self.p.parent;new=old.with_name('saved')
        old.rename(new);old.symlink_to(new,target_is_directory=True)
        with self.assertRaises(ValueError):self.locate()
    def test_missing_owner_never_falls_back(self):
        self.p.unlink()
        with self.assertRaises(ValueError):self.locate()
    def test_bounded_metadata(self):
        with self.assertRaises(ValueError):self.locate(max_bytes=len(self.data)-1)
        with self.assertRaises(ValueError):self.locate(max_bytes=0)
        self.assertEqual(self.locate(max_bytes=len(self.data)),self.p)
    def test_reuse_preserves_original(self):
        before=self.p.stat().st_mtime_ns
        self.locate();self.locate()
        self.assertEqual(self.p.read_bytes(),self.data)
        self.assertEqual(self.p.stat().st_mtime_ns,before)
''')
worker=dest/'exact_mount_contract_worker.py'
worker.write_text('''import hashlib,json,platform,time,unittest
from pathlib import Path

def main(spec):
    started=time.monotonic()
    assert not Path('STOP').exists()
    for path,digest in spec['source_hashes'].items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest
    out=Path('exact-mount-contracts');out.mkdir(exist_ok=False)
    with (out/'tests.log').open('x') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('test_pareto_exact_mount'))
    value=dict(status='PASS_BOUNDED_EXACT_MOUNT_CONTRACTS' if result.wasSuccessful() else 'FAIL_EXACT_MOUNT_CONTRACTS',
        tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),source_hashes=spec['source_hashes'],
        python=platform.python_version(),synthetic_metadata_only=True,real_asset_access=False,
        model_calls=0,metric_calls=0,statistical_calls=0,audio_calls=0,gpu_hours=0,wall_seconds=time.monotonic()-started)
    (out/'result.json').write_text(json.dumps(value,indent=2)+'\\n')
    print(json.dumps(value),flush=True)
    assert result.wasSuccessful() and result.testsRun==8
''')
files={p.name:str(p) for p in (module,tests,worker)}
spec=dict(account='cementtttt',source_hashes={p.name:sha(p) for p in (module,tests,worker)},synthetic_metadata_only=True)
folder=pack('blend-plan-exact-contract-v23',spec['account'],files,
            'from exact_mount_contract_worker import main\nmain(bundle["spec"])',spec,timeout=1800)
record=dict(utc=utc(),documents=documents,status='PREPARED_BOUNDED_EXACT_MOUNT_CONTRACTS',folder=str(folder),
            source_hashes=spec['source_hashes'],new_jobs=0,local_tests=0,metric_calls=0,gpu_hours=0,
            limitation='Software certificate only; original probe continues unchanged. No asset identity or scientific gate is inferred.')
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
progress('RESULT v23/exact mount contracts prepared; evidence='+str(dest/'receipt.json'))
checkpoint('v23 prepare bounded exact mount contracts',
           'Verify/submit the distinct synthetic metadata contract job. Preserve the original direct probe and F0 gates; no scorer recovery before original byte/provenance checks.', [dest,folder])
