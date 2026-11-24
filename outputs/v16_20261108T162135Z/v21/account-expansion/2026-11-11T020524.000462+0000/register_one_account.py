"""Register one explicitly supplied Kaggle credential through hidden TTY input."""
import contextlib
import fcntl
import getpass
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

sys.path[:0]=['src','scripts/v21','scripts/v20']
from phase_r_step import checkpoint,progress,read,reenter,sha,utc
from sonic_panel.kaggle_accounts import authenticate


def main():
    docs=reenter()
    progress('PRE-STEP user steering/add one Kaggle account: authority=explicit latest user request; duplicate check=external profile identity, no credential output; account=user-supplied/GPU=0. No job or dataset/notebook modification.')
    directory=Path.home()/'.config/sc203'
    os.environ['KAGGLE_CONFIG_DIR']=str(directory)
    for name in ['KAGGLE_USERNAME','KAGGLE_KEY']:
        os.environ.pop(name,None)
    credential=getpass.getpass('SC203 credential (hidden): ').strip()
    assert re.fullmatch(r'KGAT_[0-9a-f]+',credential), 'Invalid credential format'
    os.environ['KAGGLE_API_TOKEN']=credential
    with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
        from kaggle import api
        api.with_retry=lambda fn,*a,**kw:fn
        username=api._introspect_token(credential)
    assert username and re.fullmatch(r'[a-zA-Z0-9_-]+',username), 'Identity verification failed'
    with (directory/'profiles-registration.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        profiles_path=directory/'kaggle-profiles.json'
        profiles=read(profiles_path)
        already_registered=username in profiles['accounts']
        same=False
        if already_registered:
            filename=profiles['accounts'][username]['token_file']
            assert Path(filename).name==filename
            same=(directory/filename).read_text().strip()==credential
        if not same:
            stamp=utc().replace(':','')
            backup=directory/('kaggle-profiles-before-'+stamp+'.json')
            fd=os.open(backup,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            with os.fdopen(fd,'w') as stream:
                json.dump(profiles,stream,indent=2);stream.write('\n')
            filename='kaggle-token-'+username+'-'+stamp
            fd=os.open(directory/filename,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            with os.fdopen(fd,'w') as stream:
                stream.write(credential+'\n')
            profiles['accounts'][username]=dict(token_file=filename)
            fd,temp=tempfile.mkstemp(prefix='.profiles-',dir=directory)
            with os.fdopen(fd,'w') as stream:
                json.dump(profiles,stream,indent=2);stream.write('\n')
            os.chmod(temp,0o600);os.replace(temp,profiles_path)
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            authenticate(username)
    result=dict(utc=utc(),username=username,already_registered=already_registered,
                status='IDENTITY_VERIFIED_EXTERNAL_PROFILE_SAVED',credential_values_logged=False,
                owner_only=True,documents=docs,new_jobs=0,metric_calls=0)
    dest=Path('outputs/v16_20261108T162135Z/v21/account-expansion')/utc().replace(':','')
    dest.mkdir(parents=True,exist_ok=False)
    receipt=dest/'receipt.json';receipt.write_text(json.dumps(result,indent=2)+'\n')
    shutil.copyfile(__file__,dest/Path(__file__).name)
    remote=Path('scripts/v20/remote_v20c.py')
    value=remote.read_text()
    match=re.search(r'^ACCOUNTS=(\(.+\))$',value,re.M)
    import ast
    accounts=tuple(ast.literal_eval(match.group(1)))
    if username not in accounts:
        accounts=accounts+(username,)
        candidate=dest/'remote-allowlist-candidate.py'
        candidate.write_text(value[:match.start(1)]+repr(accounts)+value[match.end(1):])
        subprocess.run(['python3','-m','py_compile',str(candidate)],check=True)
        remote.write_text(candidate.read_text())
    auth=Path('docs/v20/AUTHORIZATION.md')
    heading='## v21c additional account — '+username
    if heading not in auth.read_text():
        with auth.open('a') as stream:
            stream.write('\n'+heading+'\n\nExplicit latest user request on 2026-11-11 authorizes adding the supplied account to the same external SC203 credential store. Verified identity: `'+username+'`; receipt `'+str(receipt)+'`, SHA256 `'+sha(receipt)+'`. The authorized personal-account set now contains '+str(len(accounts))+' profiles: '+', '.join('`'+a+'`' for a in accounts)+'. Existing private group scope applies to its SC203 resources; verify group membership separately. Actual quota, pinned private assets and bootstrap checks still precede first research use. No new scientific gate, public resource, invitation, fresh-test scoring or duplicate job is authorized. Credentials remain outside Git and owner-only.\n')
    state=Path('scripts/v21/state_checkpoint.py')
    source=state.read_text()
    source=source.replace('eight profiles: original six plus cementtttt/tnpham1710 under the additional-accounts amendment.',
                          str(len(accounts))+' profiles: '+', '.join(accounts)+' (additional-account amendments).')
    source=source.replace('eight explicitly allowed profiles only (additional-accounts amendment);',
                          str(len(accounts))+' explicitly allowed profiles only (additional-account amendments);')
    candidate=dest/'state-checkpoint-candidate.py';candidate.write_text(source)
    subprocess.run(['python3','-m','py_compile',str(candidate),str(remote)],check=True)
    state.write_text(source)
    progress('RESULT user steering/account registration: verified '+username+', external owner-only storage, '+str(len(accounts))+' authorized profiles; evidence='+str(receipt))
    checkpoint('v21 register verified additional account '+username,
        'Verify new account group membership/inventory; continue private SC203 resource sharing and original Phase R monitoring.',
        [dest,auth,remote,state])
    print(json.dumps(dict(username=username,account_count=len(accounts),status=result['status'],receipt=str(receipt))),flush=True)


if __name__=='__main__':
    try:
        main()
    except BaseException as exc:
        print(json.dumps(dict(status='ACCOUNT_REGISTRATION_REQUIRES_DIAGNOSIS',error_type=type(exc).__name__)),flush=True)
        raise SystemExit(2)
