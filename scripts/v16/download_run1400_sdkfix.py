"""Read only four authorized kernels; download all four branches with pinned SHA."""
from common import *
from remote import Session
from quota_sdk import fetch_quota
import csv, shutil, wave
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest, ApiListKernelSessionOutputRequest


def main():
    ctx=launch('download-run1400-sdkfix','scripts/v16/download_run1400_sdkfix.py',device='network',
               parameters={'account':'aajayagh','kernels':[f'sonicmaster-1400-infer-{i}' for i in range(1,5)],
                           'branches':['input','vae','sonicmaster','clean'],'gpu_hours':0,'automatic_retries':0})
    assert read(OUT/'run1400-ingest.json')['status']=='verified_light_package'
    light=OUT/'local-only/run1400_handoff_light'
    manifest=list(csv.DictReader((light/'manifest1400.csv').open(encoding='utf-8-sig')))
    inventory=list(csv.DictReader((light/'sonicmaster_wav/audio_inventory.csv').open(encoding='utf-8-sig')))
    expected={Path(r['path']).name:r for r in inventory}
    assert len(expected)==5600
    ids_by_shard={i:{r['sample_id'] for r in manifest if int(r['execution_shard'])==i-1} for i in range(1,5)}
    assert all(len(ids)==350 for ids in ids_by_shard.values())
    free=shutil.disk_usage('.').free
    assert free>=45*10**9,'Need >=45 GB free before download'
    put(OUT/'run1400-download-sdkfix-intent.json',{'utc':now(),'action':'read existing private kernel outputs only',
        'account':'aajayagh','free_disk_bytes':free,'gpu_submit_calls':0,'overwrite_originals':False,
        'inventory':artifact(light/'sonicmaster_wav/audio_inventory.csv')})
    results=[]
    for shard in range(1,5):
        stop();session=None;dest=OUT/f'run1400-download-sdkfix-k{shard}';dest.mkdir()
        local=OUT/f'local-only/run1400-wavs-sdkfix/k{shard}';local.mkdir(parents=True)
        ref=f'aajayagh/sonicmaster-1400-infer-{shard}'
        result={'utc':now(),'kernel':ref,'downloads':[],'status':'pending','gpu_submit_calls':0}
        put(dest/'intent.json',{'utc':now(),'kernel':ref,'operations':['GetKernel','ListKernelSessionOutput','download pinned WAVs'],'retries':0})
        try:
            session=Session('aajayagh',dest/'transport',{'GetKernel','GetKernelSessionStatus','ListKernelSessionOutput','GetAcceleratorQuotaStatistics'})
            request=ApiGetKernelRequest();request.user_name,request.kernel_slug=ref.split('/')
            session.operation='read_one_authorized_kernel_metadata'
            with session.api.build_kaggle_client() as client:
                remote=client.kernels.kernels_api_client.get_kernel(request)
            metadata=remote.metadata.to_dict()
            put(local/'kernel-metadata.json',metadata)
            # Metadata is retained locally; source and credentials are never printed.
            result['metadata_fields']=list(metadata)
            result['metadata_receipt']=artifact(local/'kernel-metadata.json')
            assert remote.metadata.is_private, 'Expected private teammate kernel'
            if shard==1:
                session.operation='read_aajayagh_fresh_quota'
                q=fetch_quota(session.api);g=q.gpu_quota
                put(dest/'quota.json',{'utc':now(),'account':'aajayagh',
                    'total_hours':g.total_time_allowed.total_seconds()/3600,
                    'used_hours':g.time_used.total_seconds()/3600,
                    'reserved_hours':g.time_reserved.total_seconds()/3600,
                    'available_hours':(g.total_time_allowed-g.time_used-g.time_reserved).total_seconds()/3600,
                    'refresh_utc':str(q.quota_refresh_time)})
            request=ApiListKernelSessionOutputRequest();request.user_name,request.kernel_slug=ref.split('/')
            found={};others=[];page=0
            while True:
                session.operation='list_authorized_existing_output'
                with session.api.build_kaggle_client() as client:
                    output=client.kernels.kernels_api_client.list_kernel_session_output(request)
                if output.log:
                    with (local/f'kernel-{page}.raw.log').open('x') as f:f.write(output.log)
                for item in output.files:
                    name=Path(item.file_name).name
                    if name in expected:
                        assert expected[name]['sample_id'] in ids_by_shard[shard]
                        assert name not in found
                        found[name]=(item.url,0)
                    else:others.append(item.file_name)
                if not output.next_page_token:break
                request.page_token=output.next_page_token;page+=1
            put(dest/'listing.json',{'utc':now(),'wav_names':sorted(found),'other_files':others,
                'expected':1400,'found':len(found),'signed_urls_logged':False})
            print(json.dumps({'kernel':shard,'listed_wavs':len(found)}),flush=True)
            for name,(url,size) in sorted(found.items()):
                stop();pin=expected[name];path=local/'audio'/name;path.parent.mkdir(exist_ok=True)
                if path.exists():
                    assert sha(path)==pin['sha256'],'Existing artifact mismatch; preserved'
                    status='existing_verified'
                else:
                    parsed=session.requests.utils.urlparse(url)
                    assert parsed.scheme=='https' and (parsed.hostname=='www.kaggleusercontent.com' or parsed.hostname.endswith('.googleapis.com') or parsed.hostname.endswith('.googleusercontent.com'))
                    session.storage_hosts.add(parsed.hostname)
                    status='downloaded_verified'
                    for attempt in range(2):
                        part=path.with_suffix(f'.wav.attempt{attempt+1}.part')
                        session.operation='download_pinned_wav'
                        response=session.requests.get(url,stream=True,allow_redirects=False)
                        assert response.status_code==200,'Non200 download; no retry'
                        with part.open('xb') as f:
                            for block in response.iter_content(2*1024*1024):
                                if block:f.write(block)
                        if (not size or part.stat().st_size==size) and sha(part)==pin['sha256']:
                            part.rename(path);break
                        put(dest/f'hash-mismatch-{name}-attempt{attempt+1}.json',{'utc':now(),
                            'file':name,'expected':pin['sha256'],'actual':sha(part),'retained':str(part)})
                        if attempt==1:raise AssertionError('Hash mismatch after one explicitly authorized recovery')
                with wave.open(str(path),'rb') as audio:
                    assert audio.getframerate()==44100 and audio.getnchannels()==2
                    assert audio.getnframes()==int(pin['frames']) and audio.getsampwidth()==2
                result['downloads'].append({'path':str(path),'sha256':pin['sha256'],
                    'sample_id':pin['sample_id'],'branch':pin['branch'],'bytes':path.stat().st_size,'status':status})
                if len(result['downloads'])%50==0:
                    print(json.dumps({'kernel':shard,'verified':len(result['downloads']),'expected':1400}),flush=True)
            result['status']='complete_verified' if len(found)==1400 else 'partial_missing_branches'
        except BaseException as error:
            result.update(status='blocked',error_type=type(error).__name__,http_status=getattr(error,'status',None),message=redact(str(error)))
        finally:
            if session:session.close()
            result['utc_finished']=now();put(dest/'result.json',result);results.append(result)
            print(json.dumps({'kernel':shard,'status':result['status'],'verified':len(result['downloads']),
                              'http_status':result.get('http_status'),'error_type':result.get('error_type')}),flush=True)
    verified=sum(len(r['downloads']) for r in results)
    result={'utc':now(),'verified':verified,'expected':5600,'all_hashes_verified':verified==5600,
        'status':'complete_verified' if verified==5600 else 'partial_or_blocked',
        'kernel_receipts':[artifact(OUT/f'run1400-download-sdkfix-k{i}/result.json') for i in range(1,5)],
        'gpu_hours':0,'submission_calls':0,'wall_s':time.monotonic()-ctx['start']}
    put(OUT/'run1400_download_sdkfix_receipt.json',result)
    record(ctx,'v16_run1400_download_sdkfix',[OUT/'run1400_download_sdkfix_receipt.json'],status=result['status'])
    print(json.dumps(result),flush=True)

if __name__=='__main__':main()
