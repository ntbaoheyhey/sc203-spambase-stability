"""Add a pinned Optuna without changing any existing numerical package."""
from common import *
import importlib.metadata
import sys


def versions():
    return {d.metadata['Name'].lower().replace('_','-'):d.version for d in importlib.metadata.distributions()}


def main():
    ctx=launch('selection-runtime-prepare',__file__,device='cpu-network',parameters=dict(
        optuna='4.5.0',no_real_trials=True,preserve_all_existing_package_versions=True))
    dest=OUT/'selection-runtime-prepare';dest.mkdir()
    before=versions()
    constraints=dest/'existing-package-constraints.txt'
    constraints.write_text(''.join(f'{k}=={v}\n' for k,v in sorted(before.items())))
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],existing_versions=before,
                               constraints=artifact(constraints)))
    proc=subprocess.run([sys.executable,'-m','pip','install','--disable-pip-version-check',
        '--constraint',str(constraints),'optuna==4.5.0'],text=True,capture_output=True)
    (dest/'install.redacted.log').write_text(redact(proc.stdout+'\n'+proc.stderr))
    after=versions()
    changed={k:dict(before=v,after=after.get(k)) for k,v in before.items() if after.get(k)!=v}
    result=dict(utc=now(),status='PASS' if proc.returncode==0 and not changed and after.get('optuna')=='4.5.0' else 'FAIL',
        exit_code=proc.returncode,existing_packages_changed=changed,
        added={k:v for k,v in after.items() if k not in before},packages_after=after,
        trials_started=0,new_scores=0)
    put(dest/'result.json',result)
    record(ctx,'v16_selection_runtime_prepare',[dest/'intent.json',constraints,dest/'install.redacted.log',dest/'result.json'],status=result['status'])
    print(json.dumps({k:v for k,v in result.items() if k!='packages_after'}))
    assert result['status']=='PASS'


if __name__=='__main__':main()
