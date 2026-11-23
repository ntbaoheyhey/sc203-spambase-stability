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


def read_retry_delay(error, minimum):
    """Use the longer of the normal read backoff and the server's Retry-After delay."""
    from datetime import timezone
    from email.utils import parsedate_to_datetime

    headers = getattr(getattr(error, "response", None), "headers", None) or {}
    value = headers.get("Retry-After")
    if not isinstance(value, str):
        return minimum
    value = value.strip()
    try:
        if value.isascii() and value.isdecimal():
            return max(minimum, int(value))
        until = parsedate_to_datetime(value)
        if until.tzinfo is None:
            until = until.replace(tzinfo=timezone.utc)
        return max(minimum, until.timestamp() - time.time())
    except (ValueError, TypeError, OverflowError, OSError):
        return minimum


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
            delay = read_retry_delay(error, (5, 15)[attempt])
            print(json.dumps(dict(event='STATUS_READ_RETRY',account=account,kernel_ref=ref,
                attempt=attempt+1,error=type(error).__name__,http_status=status,retry_in_s=delay)),flush=True)
            sleep(delay)


def owned_sc203_refs(account):
    """Authenticate and exhaust the owner's SC203 profile; never expose other refs."""
    from kaggle_access import authenticate
    api = authenticate(account)
    refs = set(); dropped = 0
    for page in range(1, 101):
        rows = api.kernels_list(mine=True, user=account, search='sc203',
                                page=page, page_size=100) or []
        for row in rows:
            ref = row.ref or ''
            if ref.startswith(account+'/sc203-'):
                refs.add(ref)
            else:
                dropped += 1
        if not rows:
            break
    else:
        raise RuntimeError('SC203 profile pagination incomplete; no submission')
    if not refs:
        raise RuntimeError('No authenticated SC203 profile evidence; no submission')
    return refs, dict(account=account, pages=page, scoped_refs=len(refs),
                     dropped_out_of_scope=dropped, fully_paginated=True)


def exact_ref_before_submit(account, ref):
    """Read status first; ambiguous absence requires an authenticated owner listing."""
    from requests.exceptions import HTTPError
    try:
        state = read_status(account, ref)
        return state, dict(status=state, status_http=200)
    except HTTPError as error:
        code = getattr(error.response, 'status_code', None)
        if code not in (403, 404):
            raise RuntimeError('Exact-ref status unavailable; no submission') from None
    refs, proof = owned_sc203_refs(account)
    if ref in refs:
        raise RuntimeError('Existing exact ref has unreadable status; no submission')
    return None, dict(status='ABSENT_IN_AUTHENTICATED_SC203_PROFILE',
                      status_http=code, profile=proof)
