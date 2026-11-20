"""Build pinned upstream and run fixed numerical controls entirely on Kaggle."""
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess
import sys
import time


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert (Path('/')/'kaggle/input').is_dir()
    started=time.perf_counter()
    for name,digest in spec['source_hashes'].items(): assert sha(name)==digest
    pin=json.loads(Path('src/lanes/c4/eval/zimtohrli_source_pin.json').read_text())
    out=Path('c4-zimtohrli');out.mkdir(exist_ok=False)
    source=Path('zimtohrli-source');source.mkdir(exist_ok=False)
    with (out/'build.log').open('w') as log:
        def command(args):
            subprocess.run(args,cwd=source,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=900)
        command(['git','init'])
        command(['git','remote','add','origin','https://github.com/'+pin['repo']+'.git'])
        command(['git','fetch','--depth','1','origin',pin['commit']])
        command(['git','checkout','--detach','FETCH_HEAD'])
        assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip()==pin['commit']
        command(['git','submodule','update','--init','--depth','1'])
        for row in pin['submodules']:
            assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=source/row['path'],text=True).strip()==row['sha']
        assert sha(source/'setup.py')==pin['setup_sha256']
        command([sys.executable,'-m','pip','install','--no-deps','--no-build-isolation','.'])
    import torch
    import pyohrli
    import _pyohrli
    from src.lanes.c4.eval.zimtohrli import distance
    torch.set_num_threads(2)
    assert importlib.metadata.version('pyohrli')=='0.2.1'
    t=torch.arange(48000,dtype=torch.float32)/48000
    ref=(.2*torch.sin(2*torch.pi*440*t)+.1*torch.sin(2*torch.pi*970*t))[None,:]
    noise=torch.randn(ref.shape,generator=torch.Generator().manual_seed(203))*.03
    own=distance(ref,ref,48000);changed=distance(ref,ref+noise,48000)
    silent=distance(ref*0,ref,48000);overshoot=distance(ref,ref*10,48000)
    tests=dict(self_zero=own['status']=='VALID' and abs(own['value'])<=1e-6,
        noise_larger=changed['status']=='VALID' and changed['value']>own['value'],
        unchanged_default_call=changed['value']==pyohrli.Pyohrli().distance(ref[0].numpy(),(ref+noise)[0].numpy()),
        deterministic=own==distance(ref,ref,48000),
        silence_explicit=silent['status']=='UNDEFINED_SILENT_REFERENCE',
        bounds_explicit=overshoot['status']=='OUT_OF_RANGE_NO_CLIPPING')
    try: distance(ref,ref[:,:-1],48000)
    except ValueError: tests['mismatch_rejected']=True
    else: tests['mismatch_rejected']=False
    passed=all(tests.values())
    receipt=dict(status='COMPLETE_C4_ZIMTOHRLI_TESTS' if passed else 'FAIL_C4_ZIMTOHRLI_TESTS',
        all_pass=passed,tests=tests,observations=dict(self_reference=own,noise=changed),
        source_pin=pin,source_hashes=spec['source_hashes'],binary_sha256=sha(_pyohrli.__file__),
        wrapper_sha256=sha(pyohrli.__file__),package_version=importlib.metadata.version('pyohrli'),
        compiler_version=subprocess.check_output(['c++','--version'],text=True).splitlines()[0],
        python=platform.python_version(),torch=torch.__version__,wall_s=time.perf_counter()-started,
        gpu_h=0,challenge_era_parity='NOT_VALIDATED',metric_profile='Current upstream raw distance; arithmetic-mean mono')
    (out/'result.json').write_text(json.dumps(receipt,indent=2)+'\n')
    assert passed,'Current Zimtohrli tests failed'
