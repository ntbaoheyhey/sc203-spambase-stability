"""Baseline-only CPU parity on Kaggle; embedded payload pinned before submission."""
import ast
import base64
import hashlib
import importlib.metadata
import io
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time
import zlib

PAYLOAD = "__PARITY_PAYLOAD__"


def main():
    start=time.monotonic()
    bundle=json.loads(zlib.decompress(base64.b64decode(PAYLOAD)))
    packages=bundle["packages"]
    missing=[f"{n}=={v}" for n,v in packages.items()
             if importlib.metadata.version(n)!=v]
    if missing:
        subprocess.run([sys.executable,"-m","pip","install","--quiet",*missing],check=True)
        os.execv(sys.executable,[sys.executable,*sys.argv])
    import numpy as np
    import librosa
    import soundfile as sf
    from scipy.signal import stft
    from scipy.spatial.distance import cosine,euclidean
    from skimage.metrics import structural_similarity as ssim
    dest=Path("parity50");dest.mkdir(exist_ok=False)
    def functions(source):
        nodes=[n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)]
        ns=dict(np=np,librosa=librosa,sf=sf,stft=stft,cosine=cosine,euclidean=euclidean,
                ssim=ssim,SR=44100,sr=44100,fs=44100)
        exec(compile(ast.Module(body=nodes,type_ignores=[]),"pinned-upstream","exec"),ns)
        return ns
    ctrl=functions(bundle["source"]["evaluate_control_multiple_degs_mass.py"])
    mel=functions(bundle["source"]["extract_kl_ssim_mass.py"])
    wavs={p.name:p for p in (Path.cwd().parent/"input").rglob("*.wav")}
    done=[];vectors={}
    for row in bundle["rows"]:
        assert time.monotonic()-start<3000
        sid=row["sample_id"];waves={};mels={}
        for branch in ["input","vae","sonicmaster","clean"]:
            path=wavs[f"{sid}_{branch}.wav"]
            assert hashlib.sha256(path.read_bytes()).hexdigest()==row["hashes"][branch],"H9 input hash mismatch"
            waves[branch]=ctrl["load_audio"](str(path),mono=False)
            mels[branch]=mel["get_log_mel"](str(path))
            vectors[sid+"_"+branch]=mels[branch].mean(1)
        assert abs(mel["compute_ssim"](mels["clean"],mels["clean"])-1)<1e-7
        checks=[]
        for branch in ["input","vae","sonicmaster"]:
            vals=ctrl["evaluate_sample"](waves["clean"].mean(1),waves["input"].mean(1),
                waves[branch].mean(1),row["specifics"],waves["clean"],waves["input"],waves[branch])
            scores={}
            for attr,rec in vals.items():
                key=("cosine_abs_error_after" if attr in ["mic","xband"] else
                     "msd_abs_error_after" if attr in ["small","big","mix","real"] else "abs_error_after")
                scores[attr]=float(rec[key])*(1000 if attr=="clip" else 1)
            scores["kl_x1000"]=float(mel["compute_kl"](mels[branch],mels["clean"])*1000)
            scores["ssim"]=float(mel["compute_ssim"](mels[branch],mels["clean"]))
            for metric,actual in scores.items():
                expected=row["expected"][branch][metric];tol=max(abs(expected)*1e-6,1e-12)
                checks.append(dict(branch=branch,metric=metric,actual=actual,expected=expected,
                    error=abs(actual-expected),tolerance=tol,pass_check=abs(actual-expected)<=tol))
        rec=dict(sample_id=sid,checks=checks,passed=all(c["pass_check"] for c in checks))
        (dest/(sid+".json")).write_text(json.dumps(rec,indent=2))
        done.append(rec)
        print(json.dumps({"completed":len(done),"expected":50,"passed":rec["passed"]}),flush=True)
    np.savez(dest/"mean_mel_vectors.npz",**vectors)
    result={"status":"PASS" if len(done)==50 and all(r["passed"] for r in done) else "FAIL",
        "completed":len(done),"expected":50,"checks":sum(len(r["checks"]) for r in done),
        "failed_checks":sum(not c["pass_check"] for r in done for c in r["checks"]),
        "device":"Kaggle CPU","platform":platform.platform(),"python":sys.version,
        "packages":{n:importlib.metadata.version(n) for n in packages},"new_methods_scored":False,
        "wall_s":time.monotonic()-start,"gpu_hours":0,"protocol_payload_sha256":
        hashlib.sha256(zlib.decompress(base64.b64decode(PAYLOAD))).hexdigest()}
    (dest/"result.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(result),flush=True)


if __name__=="__main__":main()
