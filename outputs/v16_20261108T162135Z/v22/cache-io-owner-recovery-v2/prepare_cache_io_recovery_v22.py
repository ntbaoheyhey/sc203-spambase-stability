"""Diagnosed owner-path recovery; original I/O job and numerical pins retained."""
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0] = ['scripts/v21','scripts/v20']
from phase_r_step import checkpoint, progress, reenter, read, sha, utc
from pack_job import BASE, pack

def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git','show','HEAD:'+str(path)]) == path.read_bytes()
    return dict(path=str(path),sha256=sha(path))

def main():
    reenter()
    root = BASE.parent
    old = BASE/'f0-cache-io-v22'
    spec = copy.deepcopy(read(old/'inputs.json'))
    previous = root/'v22/cache-io-preparation-v2/package'
    dest = root/'v22/cache-io-owner-recovery-v2'
    assert not dest.exists() and not (BASE/'f0-cache-io-r1-v22').exists()
    log = root/'v22/io-log-diagnosis/2026-11-11T125120.269880+0000/kernel.redacted.log'
    assert 'Missing or ambiguous original mounted bytes: train-audio/result.json' in log.read_text()
    assert read(old/'latest-status.json')['status'] == 'ERROR'
    audio_owner = BASE/'train-audio-p21-v22'
    ec_owner = BASE/'train-ec-p21-r1-v22'
    real = audio_owner/'collected/train-audio/result.json'
    echoed = ec_owner/'collected'/real
    assert sha(real) == sha(echoed) == spec['cache']['audio_result']['sha256']
    progress('PRE-STEP v22/cache I/O owner-path recovery preparation: authority=v22 section 5c pre-metric infrastructure recovery and fix-1; duplicate check=original I/O ERROR, one original and zero recoveries, all EC originals preserved; account=lquangnhtt CPU/GPU=0. Log proves result lookup ambiguity; the two original collection paths have identical audio-result hash. Bind exact verified notebook-owner mounts and retain all source/hash checks; no numerical, data, model or gate change.')
    package = dest/'package'
    package.mkdir(parents=True,exist_ok=False)
    for name,digest in spec['source_hashes'].items():
        source = previous/name
        assert sha(source) == digest
        target = package/name
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source,target)
    worker = (package/'f0_cache_io_worker_v22.py').read_text()
    worker = worker.replace("    cache = copy.deepcopy(spec['cache'])", "    from owner_mounted_pin_v22 import owner_result_pin\n    cache = copy.deepcopy(spec['cache'])",1)
    worker = worker.replace("unique_pin(input_root, 'train-audio/result.json', cache['audio_result'])", "owner_result_pin(input_root, spec['owner_refs']['audio'], 'train-audio/result.json', cache['audio_result'])")
    worker = worker.replace("unique_pin(input_root, 'train-ec/result.json', spec['ec_result'])", "owner_result_pin(input_root, spec['owner_refs']['ec'], 'train-ec/result.json', spec['ec_result'])")
    assert worker.count('owner_result_pin(') == 2
    (package/'f0_cache_io_worker_v22.py').write_text(worker)
    helper = Path('.qa/v21/scripts/owner_mounted_pin_v22.py')
    shutil.copyfile(helper,package/helper.name)
    test = (package/'test_cache_io_resolver_v22.py').read_text()
    test = test.replace("self.input_root / 'audio-owner'", "self.input_root / 'notebooks/account/audio-owner'")
    test = test.replace("self.input_root / 'ec-owner'", "self.input_root / 'notebooks/account/ec-owner'")
    test = test.replace("self.spec['cache'].update(", "self.spec['owner_refs'] = dict(audio='account/audio-owner', ec='account/ec-owner')\n        self.spec['cache'].update(")
    addition = '''    def test_identical_echo_does_not_steal_native_mount(self):
        echo = self.ec_mount / 'outputs/previous/collected/train-audio/result.json'
        echo.parent.mkdir(parents=True)
        shutil.copyfile(self.audio_path, echo)
        rows = self.resolve()
        self.assertEqual(len(rows), 7)
        self.assertTrue(all(str(self.audio_mount) in row['X']['path'] for row in rows.values()))

    def test_wrong_bound_owner_rejected_despite_identical_echo(self):
        self.spec['owner_refs']['audio'] = 'account/missing'
        with self.assertRaisesRegex(ValueError, 'bound original notebook result'):
            self.resolve()

    def test_owner_symlink_rejected(self):
        alias = self.input_root / 'notebooks/account/alias'
        alias.symlink_to(self.audio_mount, target_is_directory=True)
        self.spec['owner_refs']['audio'] = 'account/alias'
        with self.assertRaisesRegex(ValueError, 'Symlink'):
            self.resolve()

'''
    test = test.replace("\nif __name__ == '__main__':", '\n'+addition+"\nif __name__ == '__main__':")
    (package/'test_cache_io_resolver_v22.py').write_text(test)
    # Operational drafts remain under .qa and are compiled before use.
    for name in ('f0_cache_io_worker_v22.py','test_cache_io_resolver_v22.py'):
        draft = Path('.qa/v21/scripts')/('recovery_'+name)
        draft.write_text((package/name).read_text())
        subprocess.run(['python3','-m','py_compile',str(draft)],check=True)
    subprocess.run(['python3','-m','py_compile',*[str(p) for p in package.rglob('*.py')]],check=True)
    env = dict(os.environ,PYTHONPATH=os.pathsep.join(str(p.resolve()) for p in (package,package/'tests/v21',package/'tests/v22')))
    tested = subprocess.run([str(Path('.qa/v14-device/bin/python').absolute()),'-m','unittest',*spec['test_modules']],cwd=package,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    (dest/'tests.log').write_text(tested.stdout.replace(str(Path.home()),'<HOME>'))
    assert tested.returncode == 0 and 'Ran 31 tests' in tested.stdout, tested.stdout[-3000:]
    refs = {label:read(owner/'submission.json')['ref'].removeprefix('/code/') for label,owner in [('audio',audio_owner),('ec',ec_owner)]}
    spec.update(owner_refs=refs,expected_tests=31)
    names = [*spec['source_hashes'],helper.name]
    files = {name:str(package/name) for name in names}
    spec['source_hashes'] = {name:sha(path) for name,path in files.items()}
    entry = 'import time\nsession_started=time.monotonic()\nfrom offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nsys.path[:0]=["tests/v21","tests/v22"]\nfrom f0_cache_io_worker_v22 import main\nmain(bundle["spec"],session_started)'
    original_spec = read(old/'spec.json')
    folder = pack('f0-cache-io-r1-v22','lquangnhtt',files,entry,spec,timeout=original_spec['timeout_s'],kernels=original_spec['kernels'],datasets=original_spec['datasets'])
    record = dict(utc=utc(),status='PREPARED_DIAGNOSED_IO_OWNER_PATH_RECOVERY',original_log=pin(log),original_spec=pin(old/'spec.json'),
        native_result=pin(real),echoed_result=pin(echoed),diagnosis='Two matching result.json files exist: native audio owner and the EC owner metadata echo. Global hash search incorrectly treats verified identical copies as ambiguous.',
        remedy='Bind each result to its original notebook owner at the observed notebooks/account/slug mount. Retain all byte, source, decoded audio and latent checks; never use the echoed metadata as an audio mount.',
        folder=str(folder),tests=31,remote_attempts=1,remote_recoveries_submitted=0,model_calls=0,metric_calls=0,gpu_hours=0,
        local_tooling_deviation='First preparation resolved the venv executable symlink to base Python, losing numpy/torch. Preserve v1 test log; use absolute venv executable for v2. No remote recovery or scientific call occurred.')
    (dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
    shutil.copyfile(__file__,dest/Path(__file__).name)
    with Path('docs/v21/BLOCKED.md').open('a') as stream:
        stream.write('\n## '+utc()+' — original cache I/O lookup ambiguity diagnosed\n\n- Item: original I/O CPU profile ERROR before training/model/metrics.\n- Evidence: `'+str(dest/'receipt.json')+'`; original traceback and two identical pinned audio-result copies.\n- Attempts: one original; zero recoveries submitted.\n- Next alternative: one separately named owner-bound recovery, 31 local tests PASS, same runtime/data/model pins and CPU limit.\n- User decision: none under the allowed pre-metric recovery; no integrity or scientific gate waiver.\n')
    progress('RESULT v22/cache I/O recovery prepared: 31 tests PASS; ambiguity diagnosed from log and retained duplicate result bytes; evidence='+str(dest/'receipt.json'))
    checkpoint('v22 prepare owner-bound cache I/O recovery','Submit the single prepared CPU I/O recovery with original private inputs; collect audio and EC originals; audit complete train cache before matched F0.',[dest,folder,root/'v22/cache-io-owner-recovery-v1','docs/v21/BLOCKED.md'])
    print(json.dumps(record),flush=True)

if __name__ == '__main__':
    main()
