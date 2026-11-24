"""Kaggle-only fixture: uncertain-owner isolation must preserve other work."""
import contextlib, io, json, os, sys, tempfile, unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

# Fixtures do not authenticate or import the Kaggle SDK.
sys.modules.setdefault('kaggle_access', SimpleNamespace(authenticate=None))
sys.modules.setdefault('prepare_t0', SimpleNamespace(unpack=None))
import dispatch_mentor_cpu as dispatch


class OwnerHoldTests(unittest.TestCase):
    def fixture(self, root, name, owner, status, end=None):
        folder=root/'outputs/v25/jobs'/name;folder.mkdir(parents=True)
        row=dict(account=owner,kernel_ref=owner+'/sc203-'+name,status=status,end_utc=end)
        dispatch.write_json(folder/'manifest.json',row)
        dispatch.write_json(folder/'kernel-metadata.json',dict(enable_gpu=False))
        return folder/'manifest.json'

    def exercise(self, held):
        with tempfile.TemporaryDirectory() as directory:
            old=Path.cwd();os.chdir(directory)
            try:
                root=Path.cwd()
                uncertain=self.fixture(root,'ear-pair-e4-p0','cementtttt','SUBMITTING')
                queued=self.fixture(root,'ear-pair-e4-p1','cementtttt','PREPARED')
                active=self.fixture(root,'ear-pair-e4-old','cementtttt','RUNNING')
                ready=self.fixture(root,'ear-pair-e3-p0','tietietie','PREPARED')
                terminal=self.fixture(root,'ear-pair-e3-old','tietietie','COMPLETE')
                before=uncertain.read_bytes();commands=[];reads=[]
                def status(owner, ref):
                    reads.append(ref)
                    if ref.endswith('e4-p0'):raise RuntimeError('Unresolved exact ref')
                    return 'RUNNING'
                def command(*args):
                    commands.append(args)
                    path=Path(args[2])/'manifest.json';row=dispatch.read_json(path)
                    if args[1]=='submit':row.update(status='SUBMITTED',private_verified=True)
                    else:row.update(end_utc='fixture-collected',outputs=[])
                    dispatch.write_json(path,row)
                def committed(args, **kwargs):
                    return SimpleNamespace(returncode=0,stdout=Path(args[-1].removeprefix('HEAD:')).read_bytes())
                with patch.object(dispatch,'check'),patch.object(dispatch,'read_status',side_effect=status),patch.object(dispatch,'command',side_effect=command),patch.object(dispatch.subprocess,'run',side_effect=committed),contextlib.redirect_stdout(io.StringIO()):
                    if not held:
                        with self.assertRaises(RuntimeError):dispatch.cycle()
                        self.assertFalse(any(c[1]=='submit' for c in commands))
                        return
                    self.assertFalse(dispatch.cycle(['cementtttt']))
                self.assertEqual(uncertain.read_bytes(),before)
                self.assertEqual(dispatch.read_json(queued)['status'],'PREPARED')
                self.assertEqual(dispatch.read_json(ready)['status'],'SUBMITTED')
                self.assertEqual(dispatch.read_json(terminal)['end_utc'],'fixture-collected')
                self.assertIn(dispatch.read_json(active)['kernel_ref'],reads)
                self.assertNotIn(dispatch.read_json(uncertain)['kernel_ref'],reads)
                self.assertEqual(sum(c[1]=='submit' for c in commands),1)
            finally:os.chdir(old)

    def test_held_owner_preserves_uncertain_save_and_other_owner_progress(self):
        self.exercise(True)

    def test_no_hold_remains_fail_closed(self):
        self.exercise(False)


if __name__=='__main__':unittest.main()
