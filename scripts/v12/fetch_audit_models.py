"""Download only immutable public metric checkpoints; no Kaggle or token use."""
from continuation_common import *
import urllib.request,urllib.error

def main():
 ctx=begin('metric_model_download','scripts/v12/fetch_audit_models.py',1800)
 mutex=(OUT/'.audit-downloader.lock').open('a');fcntl.flock(mutex,fcntl.LOCK_EX|fcntl.LOCK_NB)
 pins_path=P('outputs/v5_panel_20261106T025157Z/accounts/offline-download/outputs/v5_panel_20261106T025157Z/b1/offline-assets/model-pins.json')
 pins=[p for p in read(pins_path) if 'sha256' in p];pins.sort(key=lambda p:p['repo']!='facebook/audiobox-aesthetics')
 plan={'utc':now(),'purpose':'P13 CPU learned-metric verification; no selection, train, GPU or Kaggle','pins':artifact(pins_path),'items':[{'repo':p['repo'],'revision':p['revision'],'filename':p['filename'],'sha256':p['sha256']} for p in pins],'retry':False,'network':'public pinned HuggingFace GET; no credential provided; redirect URLs not logged'}
 put(CONT/'metric-download-intent.json',plan);(CONT/'local-models').mkdir()
 reports=[]
 for index,pin in enumerate(pins):
  stop();url=f"https://huggingface.co/{pin['repo']}/resolve/{pin['revision']}/{pin['filename']}";dest=CONT/'local-models'/('audiobox.pt.partial' if 'facebook' in pin['repo'] else 'clap.pt.partial');count=0;last=time.monotonic();h=hashlib.sha256()
  try:
   req=urllib.request.Request(url,headers={'User-Agent':'SC203-pinned-CPU-audit'})
   with urllib.request.urlopen(req,timeout=30) as response, dest.open('xb') as out:
    size=response.headers.get('Content-Length');status=response.status
    print('download',pin['repo'],'HTTP',status,'expected_bytes',size,flush=True)
    while True:
     stop();block=response.read(1024*1024)
     if not block:break
     out.write(block);h.update(block);count+=len(block)
     if time.monotonic()-last>=20:print(pin['repo'],'bytes',count,flush=True);last=time.monotonic()
   report={'utc':now(),'repo':pin['repo'],'http_status':status,'data':{'path':str(dest),'bytes':count,'sha256':h.hexdigest()},'expected_sha256':pin['sha256'],'verified':h.hexdigest()==pin['sha256'],'partial_name_retained':True}
   put(CONT/f'metric-model-{index}-download.json',report);reports.append(report)
   if not report['verified']:raise RuntimeError('hash mismatch; stop model branch')
   print('verified',pin['repo'],count,flush=True)
  except Exception as exc:
   put(CONT/'metric-download-blocker.json',{'utc':now(),'repo':pin['repo'],'error_type':type(exc).__name__,'http_status':getattr(exc,'code',None),'partial_bytes':count,'action':'stop model-download branch; no retry/ref/account switch; CPU-independent work may continue'})
   raise
 put(CONT/'metric-download-complete.json',{'utc':now(),'models':reports,'new_gpu':0,'wall_s':time.monotonic()-ctx['start']})
 record(ctx,'continuation_metric_model_download',plan,[CONT/'metric-download-complete.json'],parent='v12_independent_audit',split='not_applicable')
if __name__=='__main__':
 logged('metric_model_download')
 try:main()
 except Exception as exc:print('STOP',type(exc).__name__,'see blocker receipt',flush=True);raise SystemExit(1)
