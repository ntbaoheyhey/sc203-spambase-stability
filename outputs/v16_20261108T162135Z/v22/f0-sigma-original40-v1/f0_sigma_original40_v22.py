"""Bind, retrieve and calibrate the already-registered forty-source latent support."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from urllib.parse import urlsplit

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16', 'src']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

BASE = Path('outputs/v16_20261108T162135Z')
DEST = BASE/'v22/f0-sigma-original40-v1'
CACHE = Path('.qa/v21/latent-cache-v22')


def pin(path):
    return dict(path=str(path), sha256=sha(path))


def committed(path):
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == Path(path).read_bytes(), str(path)


def prepare():
    reenter()
    assert not DEST.exists()
    paths = dict(phase_r_audit=BASE/'v22/phase-r-combined-v1/audit.json',
        phase_r_analysis=BASE/'v22/phase-r-combined-v1/analysis.json',
        calibration_analysis=BASE/'v21/phase-r-final-v1/analysis.json',
        calibration_manifest=BASE/'v20c/ablation-manifest.json',
        original_recipe=BASE/'v22/paired-f0-preparation-v1/fgd-template.json')
    for path in paths.values():
        committed(path)
    combined, initial, manifest = [read(paths[k]) for k in ('phase_r_analysis','calibration_analysis','calibration_manifest')]
    assert combined['decision_branch'] == 'CODEC_G2_ALLOWED' and len(combined['sources']) == 100
    assert set(initial['sources']) == set(manifest['sources']) and len(initial['sources']) == 40
    assert set(initial['sources']) < set(combined['sources'])
    assert {(p['path'],p['sha256']) for p in initial['evidence']} <= {(p['path'],p['sha256']) for p in combined['evidence']}
    owners, all_sources, original_receipts = [], set(), []
    for index in (1, 2):
        folder = BASE/'v20b'/('ablation-generate-'+str(index))
        result = folder/'collected/ablation-generated/result.json'
        for path in (result,folder/'spec.json'):
            committed(path)
        data, spec, submitted = read(result), read(folder/'spec.json'), read(folder/'submission.json')
        summary = folder/'summary-collection.json'
        assert read(summary)['status'] == 'COMPLETE'
        assert submitted['ref'].removeprefix('/code/') == spec['ref'] and submitted['version'] == 1
        assert not submitted['error'] and submitted['kernel_id'] > 0
        for item in read(summary)['files']:
            assert sha(item['path']) == item['sha256'] and Path(item['path']).stat().st_size == item['bytes']
            original_receipts.append(Path(item['path']))
        original_receipts.extend([summary,folder/'submission.json'])
        assert data['status'] == 'COMPLETE' and data['official_split'] == 'train' and data['metric_calls'] == 0
        wanted = {}
        for source in data['sources']:
            sid = source['source_id']
            assert sid not in all_sources
            all_sources.add(sid)
            wanted['ablation-generated/'+sid+'/EC.npy'] = source['latent_sha256']
        for row in data['rows']:
            if row['row'] == 'R7':
                assert row['pcm16_bit_identical']
                wanted['ablation-generated/'+row['source_id']+'/'+row['key']+'/Z.npy'] = row['hashes']['Z.npy']
        assert len(wanted) == len(data['sources'])*8
        owners.append(dict(name=folder.name, account=spec['account'], ref=submitted['ref'].removeprefix('/code/'),
            version=submitted['version'], kernel_id=submitted['kernel_id'], source_sha256=spec['script_sha256'],
            original_result=pin(result), original_submission=pin(folder/'submission.json'),
            original_collection=pin(summary), files=wanted))
    assert all_sources == set(initial['sources'])
    progress('PRE-STEP v22/F0 bind original sigma support: authority=v22 section 2 same prepared sigma and R codec branch; duplicate check=original EC/R7 hashes and absent calibration intent; account=original aajayagh/lquangnhtt owners, GPU=0. Preserve the prepared forty-source calibration subset while using the final hundred-source branch; no new inference, audio or metrics. Planned local latent transfer <=64 MB.')
    DEST.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(__file__,DEST/Path(__file__).name)
    plan = dict(status='BOUND_ORIGINAL40_LATENT_CALIBRATION', utc=utc(), **{k:pin(p) for k,p in paths.items()},
        owners=owners, sources=40,samples=280,arrays=320, maximum_total_bytes=64_000_000,
        calibration_implementation=pin('src/sonic_panel/fgd_calibration.py'),
        purpose='Preserve pre-existing forty-source sigma specification; the completed hundred-source analysis gates execution separately.',
        new_audio_bytes=0,new_inference_calls=0,metric_calls=0,gpu_hours=0)
    (DEST/'inputs.json').write_text(json.dumps(plan,indent=2)+'\n')
    progress('LOCAL TOOLING REPAIR v22/sigma preparation: original generators used summary-collection.json, not metadata-collection.json; submission/summary/runtime receipts were local-only while collected result bytes were already committed. Reconcile and commit these unchanged original receipts before transfer; no remote or scientific failure occurred.')
    checkpoint('v22 bind original forty-source F0 sigma calibration', 'Retrieve only the 320 hash-pinned original EC/R7 arrays, then run the registered sigma estimator once; continue train cache preparation.',[DEST,*original_receipts])
    print(json.dumps(dict(status=plan['status'],arrays=320,max_bytes=plan['maximum_total_bytes'])))


def download_owner(owner, output):
    from common import redact
    from remote_v20c import Session
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest, ApiListKernelSessionOutputRequest
    import requests
    session = None
    record = dict(utc=utc(),account=owner['account'],ref=owner['ref'],files=[],new_jobs=0,metric_calls=0,audio_bytes=0)
    original_send = requests.adapters.HTTPAdapter.send
    def bounded(adapter, request, **kwargs):
        kwargs['timeout'] = (20,45)
        return original_send(adapter,request,**kwargs)
    requests.adapters.HTTPAdapter.send = bounded
    try:
        session=Session(owner['account'],output/'transport',{'GetKernel','ListKernelSessionOutput'},read_only_account_lock=True)
        req=ApiGetKernelRequest(); req.user_name,req.kernel_slug=owner['ref'].split('/')
        with session.api.build_kaggle_client() as client:
            remote=client.kernels.kernels_api_client.get_kernel(req)
        assert remote.metadata.is_private and remote.metadata.current_version_number == owner['version']
        assert hashlib.sha256(remote.blob.source.encode()).hexdigest() == owner['source_sha256']
        req=ApiListKernelSessionOutputRequest(); req.user_name,req.kernel_slug=owner['ref'].split('/')
        wanted=owner['files']; found=set()
        for page in range(100):
            with session.api.build_kaggle_client() as client:
                listing=client.kernels.kernels_api_client.list_kernel_session_output(req)
            for item in listing.files:
                name=item.file_name
                if name not in wanted:
                    continue
                assert name not in found and name.endswith('.npy') and '..' not in Path(name).parts
                found.add(name)
                target=CACHE/owner['name']/name
                target.parent.mkdir(parents=True,exist_ok=True)
                if not target.exists():
                    assert not Path('STOP').exists() and shutil.disk_usage('.').free>=50_000_000_000
                    url=urlsplit(item.url)
                    assert url.scheme=='https' and (url.hostname=='www.kaggleusercontent.com' or url.hostname.endswith(('.googleusercontent.com','.googleapis.com')))
                    session.storage_hosts.add(url.hostname)
                    partial=target.with_name(target.name+'.partial-'+utc().replace(':',''))
                    with session.requests.Session() as http, http.get(item.url,stream=True) as response:
                        assert response.status_code==200
                        size=0
                        with partial.open('xb') as stream:
                            for block in response.iter_content(256*1024):
                                size+=len(block); assert size<=200_000
                                stream.write(block)
                    assert sha(partial)==wanted[name], 'Original latent hash mismatch; preserve partial evidence'
                    partial.rename(target)
                assert sha(target)==wanted[name]
                record['files'].append(dict(path=str(target),sha256=wanted[name],bytes=target.stat().st_size))
            if found==set(wanted) or not listing.next_page_token:
                break
            req.page_token=listing.next_page_token
        assert found==set(wanted), 'Original latent listing incomplete'
        record['status']='VERIFIED_ORIGINAL_LATENTS'
    except BaseException as exc:
        record.update(status='PARKED_LATENT_TRANSPORT',error_type=type(exc).__name__,message=redact(str(exc)))
    finally:
        if session: session.close()
        requests.adapters.HTTPAdapter.send=original_send
        (output/'result.json').write_text(json.dumps(record,indent=2)+'\n')


def collect(owner_index):
    reenter(); committed(DEST/'inputs.json')
    plan=read(DEST/'inputs.json'); owner=plan['owners'][owner_index-1]
    receipt=DEST/(owner['name']+'-collection.json')
    assert not receipt.exists()
    op=DEST/('collect-'+owner['name']+'-'+utc().replace(':','')); op.mkdir()
    progress('PRE-STEP v22/F0 original latent retrieval: authority=v22 section 2 and amendment-2; duplicate check=original owner and exclusive collection receipt; account='+owner['account']+'/GPU=0. Retrieve only missing EC/R7 arrays and require original SHA256, with bounded network and >=50 GB local disk; no audio or model/metric request.')
    env=dict(os.environ,KAGGLE_CONFIG_DIR=str(Path.home()/'.config/sc203'))
    with (op/'command.log').open('x') as stream:
        run=subprocess.run(['.qa/v15-remote/bin/python',__file__,'remote','--owner',str(owner_index),'--output',str(op)],env=env,stdout=stream,stderr=subprocess.STDOUT)
    from common import redact
    (op/'command.redacted.log').write_text(redact((op/'command.log').read_text()).replace(str(Path.home()),'<HOME>'))
    record=read(op/'result.json')
    paths=[p for p in op.rglob('*') if p.is_file() and p.name!='command.log']
    if record['status']=='VERIFIED_ORIGINAL_LATENTS':
        receipt.write_text(json.dumps(dict(status='COMPLETE',utc=utc(),owner=owner['name'],files=record['files'],operation=pin(op/'result.json')),indent=2)+'\n'); paths.append(receipt)
    else:
        with Path('docs/v21/BLOCKED.md').open('a') as stream:
            stream.write('\n## '+utc()+' — original F0 latent transport parked\n\n- Item: '+record['status']+'.\n- Evidence: `'+str(op/'result.json')+'`.\n- Attempts: one bounded original-output retrieval; verified partials retained.\n- Next alternative: diagnose transport, resume only missing arrays or calibrate on original mounted outputs.\n- User decision: none for permitted transport; no integrity waiver.\n')
        paths.append('docs/v21/BLOCKED.md')
    progress('RESULT v22/F0 original latent retrieval '+owner['name']+': '+record['status']+'; evidence='+str(op/'result.json'))
    checkpoint('v22 collect original F0 latents '+owner['name'],'Complete original sigma support, calibrate once, and continue F0 cache/profile prerequisites.',paths)
    print(json.dumps(dict(status=record['status'],files=len(record['files']))))


def calibrate():
    from sonic_panel.fgd_contracts import require_codec_branch,pinned_json
    from sonic_panel.fgd_calibration import calibrate_sigma
    reenter(); committed(DEST/'inputs.json')
    plan=read(DEST/'inputs.json')
    require_codec_branch(plan['phase_r_audit'],plan['phase_r_analysis'])
    assert sha(plan['calibration_implementation']['path'])==plan['calibration_implementation']['sha256']
    initial=pinned_json(plan['calibration_analysis']); manifest=pinned_json(plan['calibration_manifest'])
    combined=pinned_json(plan['phase_r_analysis'])
    assert set(initial['sources'])==set(manifest['sources']) and len(initial['sources'])==40
    assert {(p['path'],p['sha256']) for p in initial['evidence']} <= {(p['path'],p['sha256']) for p in combined['evidence']}
    distances={}
    for item in initial['evidence']:
        for row in pinned_json(item)['latents']:
            if row['row']=='R7':
                key=(row['source_id'],row['key']); assert key not in distances
                distances[key]=row['z_vs_ec']['l2']
    pairs=[]; total_bytes=0
    for owner in plan['owners']:
        collection=DEST/(owner['name']+'-collection.json'); committed(collection)
        for item in read(collection)['files']:
            assert sha(item['path'])==item['sha256']; total_bytes+=item['bytes']
        data=pinned_json(owner['original_result']); sources={r['source_id']:r for r in data['sources']}
        root=CACHE/owner['name']/'ablation-generated'
        for row in data['rows']:
            if row['row']=='R7':
                sid=row['source_id']; key=row['key']
                pairs.append(dict(source_id=sid,sample_id=row['sample_id'],row='R7',official_split='train',
                    EC=dict(path=str(root/sid/'EC.npy'),sha256=sources[sid]['latent_sha256']),
                    Z=dict(path=str(root/sid/key/'Z.npy'),sha256=row['hashes']['Z.npy']),audited_l2=distances[(sid,key)]))
    assert len(pairs)==280 and total_bytes<=plan['maximum_total_bytes']
    intent=DEST/'calibration-intent.json'; output=DEST/'sigma.json'
    assert not intent.exists() and not output.exists(), 'Reconcile existing scientific intent, never replay silently'
    progress('PRE-STEP v22/F0 sigma calibration: authority=v22 section 2 same prepared estimator; duplicate check=all original array hashes and absent calibration intent; account=none/GPU=0. Exact original forty-source train support, final hundred-source codec gate, zero metrics or inference.')
    intent.write_text(json.dumps(dict(utc=utc(),plan=pin(DEST/'inputs.json'),sources=40,samples=280,verified_bytes=total_bytes),indent=2)+'\n')
    checkpoint('v22 bind sole F0 sigma calculation','Execute the committed original forty-source latent RMS calibration once.',[intent])
    result=calibrate_sigma(pairs,manifest['rows'])
    result.update(source_analysis_sha256=plan['phase_r_analysis']['sha256'],calibration_analysis=plan['calibration_analysis'],
        manifest_sha256=plan['calibration_manifest']['sha256'],generation_receipts=[o['original_result'] for o in plan['owners']],
        plan=pin(DEST/'inputs.json'),preserves_prepared_40_source_support=True)
    with output.open('x') as stream: json.dump(result,stream,indent=2,allow_nan=False); stream.write('\n')
    with Path('docs/v22/DFT_DESIGN.md').open('a') as stream:
        stream.write('\n## '+utc()+' — shared F0 sigma calibrated\n\nOriginal 40-source / 280-variant stored float32 EC/R7 arrays reproduce every sealed latent distance. The unchanged RMS estimator gives sigma '+format(result['sigma'],'.12g')+'. The final 100-source codec gate is bound separately; calibration support remains the prepared forty sources. Evidence: `'+str(output)+'`, SHA256 `'+sha(output)+'`. No new audio, inference or metric call; both arms must bind this same value. Real train cache and measured GPU/session feasibility remain required.\n')
    progress('RESULT v22/F0 shared sigma verified: sources=40/samples=280; evidence='+str(output)+'; no inference or metric calls.')
    checkpoint('v22 seal shared F0 original latent sigma','Bind train cache materialization and actual GPU profiling; both arms use the sealed shared sigma.',[output,'docs/v22/DFT_DESIGN.md'])
    print(json.dumps(dict(status=result['status'],sigma=result['sigma'],sources=result['sources'])))


if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('action',choices=['prepare','collect','remote','calibrate'])
    parser.add_argument('--owner',type=int,choices=[1,2]); parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    if args.action=='prepare': prepare()
    elif args.action=='collect': collect(args.owner)
    elif args.action=='remote': download_owner(read(DEST/'inputs.json')['owners'][args.owner-1],args.output)
    else: calibrate()
