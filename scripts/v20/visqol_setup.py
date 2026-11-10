"""Pinned standalone ViSQOL build; synthetic audio only, no research requests."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request
import numpy as np
import soundfile as sf

COMMIT='c3aa2e498e0f7f14202643594335a0b9ee40bdd9'
BAZEL_SHA='0440ae4581ea5eac5cb36ed0790b1e942778eb81e3ba9bc1326f189427aef0fd'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main(spec):
    out=Path('visqol-build');out.mkdir(exist_ok=False)
    source=Path('/kaggle/temp/visqol-source')
    subprocess.run(['git','clone','--filter=blob:none','--no-checkout','https://github.com/google/visqol.git',str(source)],check=True)
    subprocess.run(['git','checkout',COMMIT],cwd=source,check=True)
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip()==COMMIT
    bazel=Path('/kaggle/temp/bazel-5.1.0')
    urllib.request.urlretrieve('https://github.com/bazelbuild/bazel/releases/download/5.1.0/bazel-5.1.0-linux-x86_64',bazel)
    assert sha(bazel)==BAZEL_SHA;bazel.chmod(0o755)
    # Transport-only mirror substitution; verified identical upstream archive.
    workspace=source/'WORKSPACE';raw=workspace.read_text()
    workspace.write_text(raw.replace(
        'http://sourceforge.net/projects/arma/files/armadillo-9.860.2.tar.xz',
        'https://distfiles.macports.org/armadillo/armadillo-9.860.2.tar.xz'))
    env=os.environ.copy();env['PYTHON_BIN_PATH']=sys.executable
    # Abseil 20210324 relied on an indirect cstdint include removed by GCC 13.
    # Supply the standard header explicitly, without changing numerical code.
    build=[str(bazel),'--batch','build',':visqol','-c','opt','--jobs=2',
        '--cxxopt=-include','--cxxopt=cstdint',
        '--host_cxxopt=-include','--host_cxxopt=cstdint',
        '--cxxopt=-DFLATBUFFERS_LOCALE_INDEPENDENT=1',
        '--host_cxxopt=-DFLATBUFFERS_LOCALE_INDEPENDENT=1']
    subprocess.run(build,cwd=source,env=env,check=True)
    shutil.copy2(source/'bazel-bin/visqol',out/'visqol')
    shutil.copy2(source/'model/libsvm_nu_svr_model.txt',out/'libsvm_nu_svr_model.txt')
    t=np.arange(480000,dtype=np.float64)/48000
    rng=np.random.default_rng(20261110)
    wave=.1*np.sin(2*np.pi*440*t)+.03*rng.normal(size=len(t))
    sf.write(out/'synthetic-reference.wav',wave,48000,subtype='PCM_16')
    sf.write(out/'synthetic-degraded.wav',wave+.05*rng.normal(size=len(t)),48000,subtype='PCM_16')
    import csv
    with (out/'synthetic.csv').open('w') as f:
        w=csv.writer(f);w.writerow(['reference','degraded'])
        for name in ('synthetic-reference.wav','synthetic-degraded.wav'):
            w.writerow([str(out/'synthetic-reference.wav'),str(out/name)])
    subprocess.run([str(out/'visqol'),'--batch_input_csv',str(out/'synthetic.csv'),
        '--results_csv',str(out/'synthetic-results.csv'),'--similarity_to_quality_model',str(out/'libsvm_nu_svr_model.txt')],check=True)
    values=list(csv.DictReader((out/'synthetic-results.csv').open()))
    scores=[float(r['moslqo']) for r in values]
    assert len(scores)==2 and all(1<=s<=5 for s in scores) and scores[0]>scores[1]
    result=dict(status='PASS',version='3.3.3',source_commit=COMMIT,bazel_sha256=BAZEL_SHA,
        binary_sha256=sha(out/'visqol'),model_sha256=sha(out/'libsvm_nu_svr_model.txt'),
        synthetic_scores=scores,mode='audio',sample_rate=48000,research_metric_calls=0,
        runtime=json.loads(Path('runtime-lock.json').read_text()),
        transport_patch='WORKSPACE Armadillo URL uses verified MacPorts mirror; upstream archive digest unchanged',
        compiler=subprocess.check_output(['g++','--version'],text=True).splitlines()[0],
        build_flags=build[1:],compatibility_patch='Explicit cstdint header; consistent FlatBuffers locale-independent mode across host and target translation units')
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
