"""Run the complete official collection checks without numerical imports."""
import fcntl
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import resource
import subprocess
import sys
import tempfile
import time
import traceback
from common import OUT, artifact, now, read, redact, stop
from b1_official_analysis import prepare_analysis, DEST
from b1_official_controller import RUN_ROOT, LOCAL_ROOT, capacity, atomic_document, verify_binding
from b1_collected_evidence import verify_collection


def committed(path):
    path = str(path)
    raw = Path(path).read_bytes()
    assert raw == subprocess.check_output(['git', 'show', 'HEAD:' + path])
    assert raw == subprocess.check_output(['git', 'show', ':' + path])
    return artifact(path)


def fresh(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def main():
    stop()
    assert not any(n in sys.modules for n in ('torch', 'numpy', 'scipy'))
    root=OUT/'v19/s2-preflight';root.mkdir(exist_ok=True)
    dest=root/f'{len(list(root.iterdir())):04d}';dest.mkdir()
    fresh(dest/'intent.json',dict(utc=now(),pid=os.getpid(),scope='verification_only',
        numerical_analysis=False,official_metric_calls=0,source=artifact(__file__)))
    start=time.monotonic();cpu=time.process_time()
    try:
        committed('docs/v16/S2_BINDING_AMENDMENT_v19.md')
        committed(DEST/'binding.json')
        binding,sources,reader,completed=prepare_analysis()
        proposed=dict(sources=sources,controller_binding=artifact(RUN_ROOT/'binding.json'),
                      parameters=read(DEST/'attempts/0001/intent.json')['parameters'])
        assert proposed==read(OUT/'v19/s2-amended-binding.json')
        # The exact immutable write which failed in v18 now verifies without mutation.
        original=artifact(DEST/'binding.json')
        atomic_document(DEST/'binding.json',proposed)
        assert artifact(DEST/'binding.json')==original
        assert sorted(p.name for p in (DEST/'attempts').iterdir())==['0000','0001']
        for name in ('groups','statistical-runtime.json','attempts/0002'):
            assert not (DEST/name).exists()
        for path in (DEST,RUN_ROOT,LOCAL_ROOT):
            assert not path.is_symlink() and path.resolve().is_relative_to(Path.cwd().resolve())
        with tempfile.TemporaryFile(dir=DEST) as stream:
            stream.write(b'v19 output-directory probe');stream.flush();os.fsync(stream.fileno())
        storage=capacity()
        runtime=read(RUN_ROOT/'runtime.json')['scorer']
        packages={n:importlib.metadata.version(n) for n in runtime['packages']}
        assert packages==runtime['packages']
        assert platform.machine()==runtime['numeric_runtime']['machine']
        assert platform.system()==runtime['numeric_runtime']['system']
        assert runtime==read(LOCAL_ROOT/'scores/binding.json')
        with (RUN_ROOT/'.controller.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            tables,evidence=verify_collection(LOCAL_ROOT/'campaign',LOCAL_ROOT/'scores',
                LOCAL_ROOT/'renders',scope='official_test',reader=reader)
            assert tables['manifest']==binding['plan']['rows']
            assert evidence['samples']==1400 and evidence['sources']==200
            verify_binding(binding)
        assert not any(n in sys.modules for n in ('torch','numpy','scipy'))
        result=dict(status='PASS',samples=evidence['samples'],sources=evidence['sources'],
            verified_artifacts=len(evidence['verified_artifacts']),
            collection=evidence,immutable_binding=original,implementations=sources,
            storage=storage,environment_packages=packages,python=platform.python_version(),
            statistics_packages={n:importlib.metadata.version(n) for n in ('numpy','scipy','matplotlib')},
            original_attempts=2,official_attempts_added=0,
            numerical_imports=False,numerical_analysis=False,metric_calls=0,model_calls=0,new_gpu_hours=0)
    except BaseException as exc:
        result=dict(status='FAIL',error=redact(str(exc)),traceback=redact(traceback.format_exc()),
            official_attempts_added=0,numerical_analysis=False,metric_calls=0,model_calls=0,new_gpu_hours=0)
    result.update(utc=now(),wall_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu)
    fresh(dest/'result.json',result)
    print(json.dumps({k:v for k,v in result.items() if k not in ('collection','traceback','implementations','environment_packages')}))
    if result['status']!='PASS':raise SystemExit(1)


if __name__=='__main__':main()
