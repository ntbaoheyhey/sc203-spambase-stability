"""Explicit two-profile Kaggle boundary, receipt every call, never retry."""
from common import *
import contextlib,io
from urllib.parse import urlsplit

PROFILES={'aajayagh':'kaggle-token','lquangnhtt':'kaggle-token-secondary-20261106'}
class RemoteStop(BaseException):
    def __init__(self,status):self.status=status

class Session:
    def __init__(self,account,dest,allowed,read_only_account_lock=False,cpu_parity_lock=False):
        stop()
        assert account in PROFILES
        assert os.environ.get('KAGGLE_CONFIG_DIR')==str(Path.home()/'.config/sc203')
        self.account=account;self.dest=Path(dest);self.dest.mkdir(parents=True,exist_ok=True)
        self.allowed=set(allowed)|{'IntrospectToken'};self.transport=[];self.blocked=False;self.storage_hosts=set();self.operation='authenticate'
        if read_only_account_lock:
            assert all(name.startswith(('Get','List','Introspect')) for name in self.allowed)
        assert not (read_only_account_lock and cpu_parity_lock)
        self.guard=mutex('remote-cpu-parity' if cpu_parity_lock else
                         'remote-read-'+account if read_only_account_lock else 'remote-controller')
        credential=Path(os.environ['KAGGLE_CONFIG_DIR'])/PROFILES[account]
        assert credential.stat().st_mode&0o077==0
        os.environ['KAGGLE_API_TOKEN']=credential.read_text().strip()
        for key in ['KAGGLE_USERNAME','KAGGLE_KEY']:os.environ.pop(key,None)
        import requests
        self.requests=requests;self.original=requests.Session.send
        def send(session,request,**kwargs):
            stop()
            if self.blocked:raise RemoteStop(None)
            url=urlsplit(request.url);endpoint=url.path.rsplit('/',1)[-1]
            if url.hostname in self.storage_hosts:safe_endpoint='signed_storage_'+self.operation
            else:
                assert url.hostname in ('api.kaggle.com','www.kaggle.com','kaggle.com'), 'Unapproved host'
                assert endpoint in self.allowed, 'Unapproved endpoint: '+endpoint
                safe_endpoint=url.path
            assert all(getattr(ad.max_retries,'total',0) in (0,None) for ad in session.adapters.values())
            kwargs['timeout']=(45,1800) if url.hostname in self.storage_hosts else 45
            kwargs['allow_redirects']=False
            response=self.original(session,request,**kwargs)
            row={'utc':now(),'account':account,'operation':self.operation,'endpoint':safe_endpoint,'method':request.method,'http_status':response.status_code,'automatic_retries':0}
            self.transport.append(row);put(self.dest/('http-'+str(len(self.transport))+'.json'),row)
            if response.status_code>=400:
                self.blocked=True;raise RemoteStop(response.status_code)
            return response
        requests.Session.send=send
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            from kaggle import api
            if api.config_values.get(api.CONFIG_NAME_USER) != account:
                os.environ['KAGGLE_API_TOKEN']=credential.read_text().strip()
                api.authenticate()
            self.api=api
            assert api.config_values.get(api.CONFIG_NAME_USER)==account,'Identity mismatch'
            api.with_retry=lambda fn,*a,**kw:fn
        put(self.dest/'identity.json',{'utc':now(),'verified_username':account,'KAGGLE_CONFIG_DIR':'<HOME>/.config/sc203','credential_values_logged':False})
    def quiet(self):
        return contextlib.ExitStack()
    def allow_storage(self,url):
        u=urlsplit(url)
        assert u.scheme=='https' and (u.hostname.endswith('.googleapis.com') or u.hostname.endswith('.googleusercontent.com'))
        self.storage_hosts.add(u.hostname)
    def close(self):
        self.requests.Session.send=self.original
        self.guard.close()
