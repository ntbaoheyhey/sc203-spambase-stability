"""Bounded read-only recovery and atomic local manifest snapshots."""
import json,os,tempfile,time
from pathlib import Path


def read_json(path):
    for attempt in range(6):
        try:return json.loads(Path(path).read_text())
        except json.JSONDecodeError:
            if attempt==5:raise
            time.sleep(.1)


def write_json(path,value):
    path=Path(path)
    data=json.dumps(value,indent=2)+'\n'
    fd,name=tempfile.mkstemp(prefix='.'+path.name+'.',suffix='.tmp',dir=path.parent)
    try:
        with os.fdopen(fd,'w') as stream:
            stream.write(data);stream.flush();os.fsync(stream.fileno())
        os.replace(name,path)
    finally:
        if os.path.exists(name):os.unlink(name)


def read_status(account,ref,*,authenticate=None,sleep=time.sleep):
    from requests.exceptions import ConnectionError,Timeout,HTTPError
    if authenticate is None:
        from kaggle_access import authenticate
    assert ref.startswith(account+'/sc203-')
    for attempt in range(3):
        try:return authenticate(account).kernels_status(ref).status.name
        except (ConnectionError,Timeout,HTTPError) as error:
            status=getattr(getattr(error,'response',None),'status_code',None)
            if isinstance(error,HTTPError) and status not in [408,429,500,502,503,504]:raise
            if attempt==2:raise
            print(json.dumps(dict(event='STATUS_READ_RETRY',account=account,kernel_ref=ref,
                attempt=attempt+1,error=type(error).__name__,http_status=status)),flush=True)
            sleep([5,15][attempt])
