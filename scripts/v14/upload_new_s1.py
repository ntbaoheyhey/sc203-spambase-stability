"""One authorized byte-identical s1 upload; no implicit existence probe/retry."""
from common import *
import contextlib,io
from urllib.parse import urlsplit
ctx=launch('new-private-s1','scripts/v14/upload_new_s1.py');lock=mutex('uploader');remote=mutex('remote-controller');stop()
account='aajayagh';ref='aajayagh/sc203-v14-inputs-s1-20261107';dest=OUT/'new-private-s1';dest.mkdir(exist_ok=True)
assert os.environ.get('KAGGLE_CONFIG_DIR')==str(Path.home()/'.config/sc203')
assert read(OUT/'prereg-commit.json')['file']['sha256']==sha(DOCS/'PREREG_v14.md')
proof=read(OUT/'old-owner-403-provenance.json');assert proof['new_ref_s1_owner']==account
old=read(V12/'remote-reconcile.json');assert old['operations'][0]['verified_username']==account and old['result']['http_status']==403
assert not (dest/'upload-intent.json').exists(), 'Intent counts as sent; reconcile only'
archive=V8/'dataset-s1/payload/SC203_v8_inputs.bin';build=read(V8/'dataset-s1/build.json')
assert archive.stat().st_size==build['bytes'] and sha(archive)==build['sha256']
profile=next(r for r in read(OUT/'token-map.json')['approved_profiles'] if r['username_label']==account)
credential=Path(os.environ['KAGGLE_CONFIG_DIR'])/profile['token_filename'];assert credential.stat().st_mode&0o077==0
os.environ['KAGGLE_API_TOKEN']=credential.read_text().strip()
for name in ['KAGGLE_USERNAME','KAGGLE_KEY']:os.environ.pop(name,None)
import requests
original=requests.Session.send;blocked=False;storage_host=None;transport=[];operation='authenticate'
class RemoteStop(BaseException):
 def __init__(self,status):self.status=status

def send(session,request,**kwargs):
 global blocked
 stop()
 if blocked:raise RemoteStop(None)
 url=urlsplit(request.url);endpoint=url.path.rsplit('/',1)[-1]
 if url.hostname==storage_host and operation=='upload_bytes':safe_endpoint='signed_blob_upload'
 else:
  assert url.hostname in ('api.kaggle.com','www.kaggle.com','kaggle.com')
  assert endpoint in ('IntrospectToken','StartBlobUpload','CreateDataset')
  safe_endpoint=url.path
 assert all(getattr(ad.max_retries,'total',0) in (0,None) for ad in session.adapters.values())
 kwargs['timeout']=(45,1800) if operation=='upload_bytes' else 45;kwargs['allow_redirects']=False
 response=original(session,request,**kwargs)
 receipt={'utc':now(),'operation':operation,'endpoint':safe_endpoint,'method':request.method,'http_status':response.status_code}
 transport.append(receipt);put(dest/('http-'+str(len(transport))+'.json'),receipt)
 if response.status_code in (403,429) or not 200<=response.status_code<300:
  blocked=True;raise RemoteStop(response.status_code)
 return response
requests.Session.send=send
result={'account':account,'dataset':ref,'old_ref':'aajayagh/sc203-v8-inputs-20261107-s1','deviation':'byte-identical new ref','gpu_submissions':0,'old_ref_calls':0,'automatic_retries':0}
class ProgressReader(io.BufferedReader):
 def __init__(self,raw):super().__init__(raw);self.last=0
 def read(self,*args):
  value=super().read(*args)
  if self.tell()-self.last>=64*1024*1024:
   self.last=self.tell();stop();put(dest/('local-position-'+str(self.last)+'.json'),{'utc':now(),'local_stream_position_bytes':self.last,'total_bytes':build['bytes'],'remote_accepted_bytes':None})
  return value
try:
 with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
  from kaggle import api
  from kaggle.models.upload_file import UploadFile
  from kagglesdk.blobs.types.blob_api_service import ApiStartBlobUploadRequest,ApiBlobType
  from kagglesdk.datasets.types.dataset_api_service import ApiCreateDatasetRequest
  assert api.config_values.get(api.CONFIG_NAME_USER)==account
  api.with_retry=lambda fn,*a,**kw:fn
  stop()
  put(dest/'upload-intent.json',{'utc':now(),'account':account,'dataset':ref,'private':True,'archive':artifact(archive),'bytes':build['bytes'],'old_original_intent':artifact(V8/'dataset-s1/upload-intent.json'),'old_recovery_intent':artifact(V8/'dataset-s1/upload-recovery-1-intent.json'),'owner_403_proof':artifact(OUT/'old-owner-403-provenance.json'),'new_ref_attempt':1,'maximum_new_ref_attempts':1,'reason':'Explicit v14 NEW_PRIVATE_REF exception; owner-token403 already proven by v12. No old-ref retry.'})
  operation='start_blob_upload';req=ApiStartBlobUploadRequest();req.type=ApiBlobType.DATASET;req.name=archive.name;req.content_length=build['bytes'];req.last_modified_epoch_seconds=int(archive.stat().st_mtime)
  with api.build_kaggle_client() as client:blob=client.blobs.blob_api_client.start_blob_upload(req)
  url=urlsplit(blob.create_url);assert url.scheme=='https' and (url.hostname.endswith('.googleapis.com') or url.hostname.endswith('.googleusercontent.com'))
  storage_host=url.hostname;operation='upload_bytes'
  with archive.open('rb',buffering=0) as raw,ProgressReader(raw) as stream:
   response=requests.Session().put(blob.create_url,data=stream,headers={'Content-Length':str(build['bytes'])},allow_redirects=False,timeout=(45,1800))
  assert response.status_code in (200,201)
  put(dest/'bytes-uploaded.json',{'utc':now(),'http_status':response.status_code,'bytes':build['bytes'],'archive_sha256':build['sha256'],'signed_url_or_blob_token_logged':False})
  stop();operation='create_private_dataset';request=ApiCreateDatasetRequest();request.title='SC203 v14 inputs s1 20261107';request.slug=ref.split('/')[1];request.owner_slug=account;request.license_name='other';request.description='Private research inputs; original source licenses apply. Byte-identical locked SC203 archive; no sharing.';request.is_private=True;request.category_ids=[]
  upload=UploadFile();upload.token=blob.token;request.files=[upload]
  with api.build_kaggle_client() as client:created=client.datasets.dataset_api_client.create_dataset(request)
  assert not created.error
  result.update(status='created_pending_remote_hash',archive_sha256=build['sha256'],bytes=build['bytes'])
except BaseException as error:
 result.update(status='blocked',operation=operation,error_type=type(error).__name__,http_status=getattr(error,'status',getattr(getattr(error,'response',None),'status_code',None)),action='STOP_SHARD; retain intent; never resend')
finally:
 result.update(utc=now(),http_requests=transport,wall_s=time.monotonic()-ctx['start'],cpu_s=time.process_time()-ctx['cpu_start'])
 put(dest/'upload-result.json',result)
 record(ctx,'v14_new_private_s1',[dest/'upload-result.json'],status=result['status'])
print(json.dumps(result))
