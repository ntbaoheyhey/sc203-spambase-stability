"""Accept user-supplied credentials without echo; store only outside Git."""
import contextlib
import fcntl
import getpass
import io
import json
import os
from pathlib import Path
import re
import sys
import tempfile

sys.path[:0] = ['src', 'scripts/v21']
from phase_r_step import progress, read, reenter, utc
from sonic_panel.kaggle_accounts import authenticate

def main():
    docs = reenter()
    progress('PRE-STEP user steering/add two Kaggle accounts: authority=explicit current user request; duplicate check=existing external profile names and verified identity, tokens never logged; account=two user-supplied credentials/GPU=0. Register credentials only, no resource mutation or job.')
    directory = Path.home()/'.config/sc203'
    os.environ['KAGGLE_CONFIG_DIR'] = str(directory)
    for key in ['KAGGLE_USERNAME', 'KAGGLE_KEY']:
        os.environ.pop(key, None)
    credentials = [getpass.getpass('Credential '+str(i+1)+' (hidden): ') for i in range(2)]
    result = dict(utc=utc(),documents=docs,credential_values_logged=False,accounts=[],new_jobs=0,metric_calls=0)
    for credential in credentials:
        assert re.fullmatch(r'KGAT_[0-9a-f]+', credential.strip()), 'Invalid credential format'
        credential = credential.strip()
        os.environ['KAGGLE_API_TOKEN'] = credential
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            from kaggle import api
            username = api._introspect_token(credential)
        assert username and re.fullmatch(r'[a-zA-Z0-9_-]+', username), 'Identity verification failed'
        with (directory/'profiles-registration.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            profiles_path = directory/'kaggle-profiles.json'
            profiles = read(profiles_path)
            existing = username in profiles['accounts']
            if not existing:
                filename = 'kaggle-token-'+username+'-20261111'
                path = directory/filename
                fd = os.open(path, os.O_WRONLY|os.O_CREAT|os.O_EXCL, 0o600)
                with os.fdopen(fd, 'w') as stream:
                    stream.write(credential+'\n')
                profiles['accounts'][username] = dict(token_file=filename)
                fd, temporary = tempfile.mkstemp(prefix='.profiles-',dir=directory)
                with os.fdopen(fd, 'w') as stream:
                    json.dump(profiles,stream,indent=2)
                    stream.write('\n')
                os.chmod(temporary, 0o600)
                os.replace(temporary, profiles_path)
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                authenticate(username)
        result['accounts'].append(dict(username=username,already_registered=existing,status='IDENTITY_VERIFIED_EXTERNAL_PROFILE_SAVED',token_logged=False))
    dest = Path('outputs/v16_20261108T162135Z/v21/account-expansion')/utc().replace(':','')
    dest.mkdir(parents=True,exist_ok=False)
    (dest/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')
    progress('RESULT user steering/add two Kaggle accounts: identities verified and external owner-only credential profiles saved; receipt='+str(dest/'receipt.json'))
    print(json.dumps(dict(receipt=str(dest/'receipt.json'),accounts=result['accounts'])),flush=True)

if __name__ == '__main__':
    try:
        main()
    except BaseException as exc:
        print(json.dumps(dict(status='ACCOUNT_REGISTRATION_REQUIRES_DIAGNOSIS',error_type=type(exc).__name__)),flush=True)
        raise SystemExit(2)
