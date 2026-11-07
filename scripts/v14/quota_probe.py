"""One read-only identity/quota probe using an explicit approved SC203 profile."""
from common import *
import argparse,contextlib,io
from urllib.parse import urlsplit
parser=argparse.ArgumentParser();parser.add_argument('--account',choices=['aajayagh','lquangnhtt'],required=True);a=parser.parse_args()
account=a.account;ctx=launch('quota-'+account,'scripts/v14/quota_probe.py');guard=mutex('remote-controller')
assert os.environ.get('KAGGLE_CONFIG_DIR')==str(Path.home()/'.config/sc203')
mapdata=read(OUT/'token-map.json');profile=next(r for r in mapdata['approved_profiles'] if r['username_label']==account)
assert profile['label']=='SC203' and profile['exists']
credential=Path(os.environ['KAGGLE_CONFIG_DIR'])/profile['token_filename'];assert credential.stat().st_mode&0o077==0
# This script never reads an OTHER account credential or prints a credential.
os.environ['KAGGLE_API_TOKEN']=credential.read_text().strip()
for name in ['KAGGLE_USERNAME','KAGGLE_KEY']:os.environ.pop(name,None)
import requests
transport=[];blocked=False;original=requests.Session.send
class RemoteStop(BaseException):
 def __init__(self,status):self.status=status

def send(session,request,**kw):
 global blocked
 if blocked:raise RemoteStop(None)
 endpoint=urlsplit(request.url).path
 assert endpoint.rsplit('/',1)[-1] in ('IntrospectToken','GetAcceleratorQuotaStatistics')
 assert all(getattr(ad.max_retries,'total',0) in (0,None) for ad in session.adapters.values())
 kw['timeout']=45;kw['allow_redirects']=False
 response=original(session,request,**kw)
 transport.append({'utc':now(),'endpoint':endpoint,'method':request.method,'http_status':response.status_code})
 if response.status_code in (403,429) or 300<=response.status_code<400:
  blocked=True;raise RemoteStop(response.status_code)
 return response
requests.Session.send=send
result={'account':account,'KAGGLE_CONFIG_DIR':'<HOME>/.config/sc203','old_dataset_calls':0,'upload_or_gpu':0}
try:
 with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
  from kaggle import api
  assert api.config_values.get(api.CONFIG_NAME_USER)==account
  api.with_retry=lambda fn,*args,**kwargs:fn
  result['verified_username']=api.config_values[api.CONFIG_NAME_USER]
  # config_values is the CLI config-view source; project only username.
  result['config_view_projection']={'username':api.config_values[api.CONFIG_NAME_USER]}
  q=api.quota_view();g=q.gpu_quota
  result.update(status='verified',total_hours=g.total_time_allowed.total_seconds()/3600,used_hours=g.time_used.total_seconds()/3600,reserved_hours=g.time_reserved.total_seconds()/3600,available_hours=(g.total_time_allowed-g.time_used-g.time_reserved).total_seconds()/3600,reset_utc=str(q.quota_refresh_time))
except BaseException as error:
 result.update(status='blocked',error_type=type(error).__name__,http_status=getattr(error,'status',getattr(getattr(error,'response',None),'status_code',None)))
finally:
 result.update(utc=now(),transport=transport,response_or_credential_text_logged=False)
 put(OUT/('quota-'+account+'.json'),result)
 record(ctx,'v14_quota_'+account,[OUT/('quota-'+account+'.json')],status='complete' if result['status']=='verified' else 'blocked')
print(json.dumps(result))
