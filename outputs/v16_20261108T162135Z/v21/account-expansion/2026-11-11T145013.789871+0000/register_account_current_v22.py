"""Register the explicitly supplied credential without logging its value."""
import ast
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

sys.path[:0] = ['src', 'scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from sonic_panel.kaggle_accounts import authenticate


def main():
    documents = reenter()
    prior_state = Path('docs/v21/STATE.md').read_text()
    next_action = next(line.removeprefix('Exact next action: ') for line in
                       prior_state.splitlines() if line.startswith('Exact next action: '))
    progress('PRE-STEP v22/user-requested account registration: authority=latest explicit user request; '
             'duplicate check=verified identity and external SC203 profile names; account=user-supplied, '
             'GPU=0. Preserve research state; no remote job or resource sharing mutation.')
    directory = Path.home()/'.config/sc203'
    os.environ['KAGGLE_CONFIG_DIR'] = str(directory)
    for name in ('KAGGLE_USERNAME', 'KAGGLE_KEY'):
        os.environ.pop(name, None)
    credential = getpass.getpass('SC203 credential (hidden): ').strip()
    assert re.fullmatch(r'KGAT_[0-9a-f]+', credential), 'Invalid credential format'
    os.environ['KAGGLE_API_TOKEN'] = credential
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        from kaggle import api
        api.with_retry = lambda fn, *args, **kwargs: fn
        username = api._introspect_token(credential)
    assert username and re.fullmatch(r'[a-zA-Z0-9_-]+', username)
    with (directory/'profiles-registration.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        profiles_path = directory/'kaggle-profiles.json'
        profiles = read(profiles_path)
        previous_names = sorted(profiles['accounts'])
        already_registered = username in profiles['accounts']
        same = False
        if already_registered:
            filename = profiles['accounts'][username]['token_file']
            assert Path(filename).name == filename
            same = (directory/filename).read_text().strip() == credential
        if not same:
            stamp = utc().replace(':', '')
            backup = directory/('kaggle-profiles-before-'+stamp+'.json')
            fd = os.open(backup, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, 'w') as stream:
                json.dump(profiles, stream, indent=2)
                stream.write('\n')
            filename = 'kaggle-token-'+username+'-'+stamp
            fd = os.open(directory/filename, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, 'w') as stream:
                stream.write(credential+'\n')
            profiles['accounts'][username] = dict(token_file=filename)
            fd, temporary = tempfile.mkstemp(prefix='.profiles-', dir=directory)
            with os.fdopen(fd, 'w') as stream:
                json.dump(profiles, stream, indent=2)
                stream.write('\n')
            os.chmod(temporary, 0o600)
            os.replace(temporary, profiles_path)
        saved_file = directory/profiles['accounts'][username]['token_file']
        assert not saved_file.stat().st_mode & 0o077
        assert not profiles_path.stat().st_mode & 0o077
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            authenticate(username)
        names = sorted(profiles['accounts'])
    del credential
    destination = Path('outputs/v16_20261108T162135Z/v21/account-expansion')/utc().replace(':', '')
    destination.mkdir(parents=True, exist_ok=False)
    result = dict(utc=utc(), username=username, already_registered=already_registered,
                  same_credential=same, status='IDENTITY_VERIFIED_EXTERNAL_PROFILE_SAVED',
                  owner_only=True, credential_values_logged=False, documents=documents,
                  previous_profile_names=previous_names, profile_names=names,
                  new_jobs=0, metric_calls=0, gpu_hours=0,
                  research_use='Requires private asset, bootstrap and fresh quota verification')
    receipt = destination/'receipt.json'
    receipt.write_text(json.dumps(result, indent=2)+'\n')
    shutil.copyfile(__file__, destination/Path(__file__).name)
    remote = Path('scripts/v20/remote_v20c.py')
    source = remote.read_text()
    match = re.search(r'^ACCOUNTS=(\(.+\))$', source, re.M)
    assert match
    accounts = tuple(ast.literal_eval(match.group(1)))
    assert set(previous_names) <= set(accounts)
    if username not in accounts:
        accounts += (username,)
        candidate = Path('.qa/v21/scripts/remote_allowlist_current_v22.py')
        candidate.write_text(source[:match.start(1)]+repr(accounts)+source[match.end(1):])
        subprocess.run(['python3', '-m', 'py_compile', str(candidate)], check=True)
        remote.write_text(candidate.read_text())
    assert set(names) == set(accounts)
    authorization = Path('docs/v20/AUTHORIZATION.md')
    marker = '## v22 additional account credential — '+username
    if marker not in authorization.read_text():
        with authorization.open('a') as stream:
            stream.write('\n'+marker+'\n\nExplicit user request in this continuation authorizes storing '
                         'the supplied account in the same external SC203 credential store. Verified identity: `'+
                         username+'`; '+('existing profile updated' if already_registered else 'new profile added')+
                         '. Receipt: `'+str(receipt)+'`, SHA256 `'+sha(receipt)+'`. The authorized set contains '+
                         str(len(accounts))+' profiles: '+', '.join('`'+name+'`' for name in accounts)+'. '+
                         'This direct account request extends the earlier count limit only for this verified identity. '
                         'Credentials are owner-only and outside Git; no credential value is logged. '
                         'Private asset access, passing bootstrap and real quota remain prerequisites before research use. '
                         'No scientific gate, public sharing, invitation, duplicate job, fresh-test scoring or other-project '
                         'access is authorized. Existing private SC203 group scope is unchanged.\n')
    state = Path('scripts/v21/state_checkpoint.py')
    source = state.read_text()
    source, n1 = re.subn(r'\d+ profiles: [^\n\x27]+ \(additional-account amendments\)\.',
                        str(len(accounts))+' profiles: '+', '.join(accounts)+' (additional-account amendments).', source)
    source, n2 = re.subn(r'\d+ explicitly allowed profiles only \(additional-account amendments\);',
                        str(len(accounts))+' explicitly allowed profiles only (additional-account amendments);', source)
    assert n1 == 1 and n2 == 1
    candidate = Path('.qa/v21/scripts/state_accounts_current_v22.py')
    candidate.write_text(source)
    subprocess.run(['python3', '-m', 'py_compile', str(candidate)], check=True)
    state.write_text(source)
    progress('RESULT v22/account registration: '+username+', '+str(len(accounts))+
             ' verified profile names, external owner-only credential saved; evidence='+str(receipt)+
             '. Private assets/bootstrap/quota not inferred; ongoing research resume action retained.')
    checkpoint('v22 register user-supplied account '+username, next_action,
               [destination, authorization, remote, state])
    print(json.dumps(dict(username=username, account_count=len(accounts),
                          already_registered=already_registered, status=result['status'], receipt=str(receipt))), flush=True)


if __name__ == '__main__':
    try:
        main()
    except BaseException as error:
        print(json.dumps(dict(status='REGISTRATION_REQUIRES_DIAGNOSIS', error_type=type(error).__name__)), flush=True)
        raise SystemExit(2)
