"""Resume verified WAVs using bounded concurrent read-only transfers."""
from common import *
from remote import Session
from quota_sdk import fetch_quota
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlsplit
import csv
import shutil
import threading
import wave
import requests
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest, ApiListKernelSessionOutputRequest


def main():
    ctx=launch('download-run1400-parallel','scripts/v16/download_run1400_parallel.py',device='network',
               parameters={'account':'aajayagh','workers':8,'gpu_hours':0,'automatic_retries':0,'resume_verified':True})
    guard=mutex('run1400-download')
    assert shutil.disk_usage('.').free>=45*10**9
    assert read(OUT/'download-sdkfix-controlled-stop.json')['stopped']
    dest=OUT/'run1400-download-parallel';dest.mkdir()
    light=OUT/'local-only/run1400_handoff_light'
    inventory=list(csv.DictReader((light/'sonicmaster_wav/audio_inventory.csv').open(encoding='utf-8-sig')))
    expected={Path(r['path']).name:r for r in inventory}
    roster=list(csv.DictReader((light/'manifest1400.csv').open()))
    ids_by_shard={i:{r['sample_id'] for r in roster if int(r['execution_shard'])==i-1} for i in range(1,5)}
    parity=sorted({r['sample_id'] for r in roster},key=lambda s:hashlib.sha256((s+'v16-parity').encode()).hexdigest())[:50]
    put(dest/'intent.json',{'utc':now(),'account':'aajayagh','kernels':[f'aajayagh/sonicmaster-1400-infer-{i}' for i in range(1,5)],
        'inventory':artifact(light/'sonicmaster_wav/audio_inventory.csv'),'workers':8,
        'mutation_calls':0,'gpu_hours':0,'parity_ids':parity,'partial_files_preserved':True})
    all_results=[]
    for shard in range(1,5):
        stop(); folder=dest/f'k{shard}';folder.mkdir()
        local=OUT/f'local-only/run1400-wavs-sdkfix/k{shard}';local.mkdir(parents=True,exist_ok=True)
        audio=local/'audio';audio.mkdir(exist_ok=True)
        ref=f'aajayagh/sonicmaster-1400-infer-{shard}'
        session=None; found={}; result={'utc':now(),'kernel':ref,'files':[],'status':'pending'}
        try:
            session=Session('aajayagh',folder/'transport',{'GetKernel','GetKernelSessionStatus','ListKernelSessionOutput','GetAcceleratorQuotaStatistics'})
            session.operation='read_authorized_kernel_metadata'
            req=ApiGetKernelRequest();req.user_name,req.kernel_slug=ref.split('/')
            with session.api.build_kaggle_client() as client:
                remote=client.kernels.kernels_api_client.get_kernel(req)
            assert remote.metadata.is_private
            put(local/'parallel-kernel-metadata.json',remote.metadata.to_dict())
            # Source is kept untracked; enables exact inference/evaluation provenance audit.
            with (local/'parallel-kernel-source.txt').open('x') as f:f.write(remote.blob.source)
            session.operation='read_authorized_kernel_terminal_session'
            status=session.api.kernels_status(ref)
            put(local/'parallel-kernel-status.json',status.to_dict())
            assert status.status.name in ('COMPLETE','ERROR','CANCELLED')
            if shard==1:
                session.operation='read_account_quota'
                q=fetch_quota(session.api);g=q.gpu_quota
                put(folder/'quota.json',{'utc':now(),'account':'aajayagh','used_hours':g.time_used.total_seconds()/3600,
                    'reserved_hours':g.time_reserved.total_seconds()/3600,'total_hours':g.total_time_allowed.total_seconds()/3600,
                    'refresh_utc':str(q.quota_refresh_time)})
            req=ApiListKernelSessionOutputRequest();req.user_name,req.kernel_slug=ref.split('/')
            page=0
            while True:
                session.operation='list_authorized_existing_output'
                with session.api.build_kaggle_client() as client:
                    listing=client.kernels.kernels_api_client.list_kernel_session_output(req)
                if listing.log:
                    with (local/f'parallel-kernel-{page}.raw.log').open('x') as f:f.write(listing.log)
                for item in listing.files:
                    name=Path(item.file_name).name
                    if name not in expected:continue
                    assert name not in found and expected[name]['sample_id'] in ids_by_shard[shard]
                    url=urlsplit(item.url)
                    assert url.scheme=='https' and (url.hostname=='www.kaggleusercontent.com' or url.hostname.endswith('.googleapis.com') or url.hostname.endswith('.googleusercontent.com'))
                    found[name]=item.url
                if not listing.next_page_token:break
                req.page_token=listing.next_page_token;page+=1
            put(folder/'listing.json',{'utc':now(),'wav_names':sorted(found),'expected':1400,'found':len(found),'signed_urls_logged':False})
        except BaseException as error:
            result.update(status='blocked_metadata',error_type=type(error).__name__,http_status=getattr(error,'status',None),message=redact(str(error)))
        finally:
            if session:session.close()
        # API session/credential lock is released before parallel storage GETs.
        # Requests to signed storage contain no Kaggle authentication header.
        if result['status']=='pending':
            halted=threading.Event()
            def fetch(name):
                if halted.is_set():return {'name':name,'status':'not_started_after_path_stop'}
                stop(); pin=expected[name];path=audio/name
                receipt={'utc':now(),'name':name,'sample_id':pin['sample_id'],'branch':pin['branch']}
                try:
                    if path.exists():
                        assert sha(path)==pin['sha256'],'Existing file hash mismatch; preserve and stop'
                        receipt['status']='existing_verified'
                    else:
                        for attempt in (1,2):
                            if halted.is_set():return {'name':name,'status':'not_started_after_path_stop'}
                            part=path.with_suffix(f'.wav.parallel-attempt{attempt}.part')
                            with requests.Session() as http:
                                assert all(ad.max_retries.total==0 for ad in http.adapters.values())
                                response=http.get(found[name],stream=True,allow_redirects=False,timeout=(45,180))
                                put(folder/f'{name}-http{attempt}.json',{'utc':now(),'method':'GET','host':urlsplit(found[name]).hostname,
                                    'http_status':response.status_code,'automatic_retries':0,'authentication_header':False})
                                if response.status_code!=200:
                                    halted.set();raise RuntimeError(f'HTTP {response.status_code}; shard path halted')
                                with part.open('xb') as f:
                                    for block in response.iter_content(2*1024*1024):
                                        if block:f.write(block)
                            actual=sha(part)
                            if actual==pin['sha256']:
                                part.rename(path);break
                            put(folder/f'{name}-mismatch{attempt}.json',{'utc':now(),'expected':pin['sha256'],'actual':actual,'retained':str(part)})
                            if attempt==2:halted.set();raise AssertionError('Hash mismatch after one authorized recovery')
                        receipt['status']='downloaded_verified'
                    with wave.open(str(path),'rb') as wav:
                        assert (wav.getframerate(),wav.getnchannels(),wav.getsampwidth(),wav.getnframes())==(44100,2,2,int(pin['frames']))
                    receipt.update(path=str(path),sha256=pin['sha256'],bytes=path.stat().st_size)
                except BaseException as error:
                    halted.set();receipt.update(status='blocked',error_type=type(error).__name__,message=redact(str(error)))
                put(folder/f'{name}-result.json',receipt)
                return receipt
            names=sorted(found,key=lambda n:(expected[n]['sample_id'] not in parity,n))
            with ThreadPoolExecutor(max_workers=8) as pool:
                futures={pool.submit(fetch,n):n for n in names}
                for future in as_completed(futures):
                    row=future.result();result['files'].append(row)
                    if len(result['files'])%100==0:
                        print(json.dumps({'kernel':shard,'processed':len(result['files']),'expected':1400,'halted':halted.is_set()}),flush=True)
            result['verified']=sum(r['status'].endswith('_verified') for r in result['files'])
            result['status']='complete_verified' if result['verified']==1400 else 'partial_or_blocked'
        put(folder/'result.json',result);all_results.append(result)
        print(json.dumps({'kernel':shard,'status':result['status'],'verified':result.get('verified',0)}),flush=True)
    verified=sum(r.get('verified',0) for r in all_results)
    receipt={'utc':now(),'status':'complete_verified' if verified==5600 else 'partial_or_blocked',
             'verified':verified,'expected':5600,'all_hashes_verified':verified==5600,'gpu_hours':0,
             'kernel_receipts':[artifact(dest/f'k{i}/result.json') for i in range(1,5)]}
    put(OUT/'run1400_download_parallel_receipt.json',receipt)
    record(ctx,'v16_run1400_download_parallel',[OUT/'run1400_download_parallel_receipt.json'],status=receipt['status'])


if __name__=='__main__': main()
