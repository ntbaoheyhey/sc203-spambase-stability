"""Watch one authorized v16 kernel and collect its terminal outputs, no submission."""
from common import *
import argparse
from urllib.parse import urlsplit
from remote import Session


def main():
    p=argparse.ArgumentParser();p.add_argument('--kind',choices=['cpu-parity','val64'],required=True)
    p.add_argument('--attempt',default='v2')
    args=p.parse_args();assert re.fullmatch(r'[a-z0-9-]+',args.attempt)
    account='aajayagh' if args.kind=='cpu-parity' else 'lquangnhtt'
    folder=OUT/('kaggle-'+args.kind);intent=read(folder/'submission-intent.json')
    ref=intent['kernel'];assert ref.startswith(account+'/')
    ctx=launch('collect-'+args.kind+'-'+args.attempt,'scripts/v16/collect_kernel.py',device='network',parameters={'read_only':True,'attempt':args.attempt})
    guard=mutex('collect-'+args.kind);local=OUT/('local-only/kaggle-'+args.kind+'-collected-'+args.attempt);local.mkdir()
    audit=folder/('collection-'+args.attempt);audit.mkdir()
    put(audit/'intent.json',{'utc':now(),'kernel':ref,'operations':['GetKernelSessionStatus','ListKernelSessionOutput','GET returned HTTPS output URLs'],'submissions':0,'reason':'Fix local output-host allowlist to include observed Kaggle output CDN; prior failure preserved.'})
    result={'status':'watching','ref':ref,'gpu_launches':0,'retries':0};files=[]
    try:
        for poll in range(90):
            stop();session=None;dest=audit/'polls'/str(poll)
            try:
                session=Session(account,dest,{'GetKernelSessionStatus','ListKernelSessionOutput'},read_only_account_lock=True)
                session.operation='read_existing_v16_kernel_status'
                status=session.api.kernels_status(ref).status.name
                put(dest/'status.json',{'utc':now(),'status':status,'ref':ref})
                if status in ['COMPLETE','ERROR','CANCELLED']:
                    from kagglesdk.kernels.types.kernels_api_service import ApiListKernelSessionOutputRequest
                    request=ApiListKernelSessionOutputRequest();request.user_name,request.kernel_slug=ref.split('/')
                    pages=[];urls={}
                    while True:
                        session.operation='list_existing_v16_terminal_output'
                        with session.api.build_kaggle_client() as client:
                            listing=client.kernels.kernels_api_client.list_kernel_session_output(request)
                        pages.append(listing.log or '')
                        for f in listing.files:
                            name=Path(f.file_name)
                            assert not name.is_absolute() and '..' not in name.parts
                            u=urlsplit(f.url)
                            assert u.scheme=='https' and (u.hostname=='www.kaggleusercontent.com' or u.hostname.endswith('.googleusercontent.com') or u.hostname.endswith('.googleapis.com')),'Unexpected output host'
                            urls[str(name)]=f.url
                        if not listing.next_page_token:break
                        request.page_token=listing.next_page_token
                    (local/'kernel.raw.log').write_text(chr(10).join(pages))
                    result['remote_status']=status
                    break
            finally:
                if session:session.close()
            time.sleep(60)
        else:raise TimeoutError('Bounded watcher expired; inspect existing kernel without resubmission')
        import requests
        for name,url in urls.items():
            stop();path=local/name;path.parent.mkdir(parents=True,exist_ok=True)
            with requests.Session() as http:
                assert all(ad.max_retries.total==0 for ad in http.adapters.values())
                response=http.get(url,allow_redirects=False,stream=True,timeout=(30,180))
                assert response.status_code==200,'H9 output download HTTP '+str(response.status_code)
                with path.open('xb') as f:
                    for block in response.iter_content(1024*1024):
                        if block:f.write(block)
            files.append(dict(artifact(path),bytes=path.stat().st_size))
        result.update(status='collected',files=files)
    except BaseException as e:
        result.update(status='blocked_no_relaunch',error_type=type(e).__name__,
            http_status=getattr(e,'status',None),message=redact(str(e)))
    result['utc']=now();put(audit/'result.json',result)
    record(ctx,'v16_collect_'+args.kind+'_'+args.attempt,[audit/'result.json'],status=result['status'])
    print(json.dumps({k:v for k,v in result.items() if k!='files'}),flush=True)


if __name__=='__main__':main()
