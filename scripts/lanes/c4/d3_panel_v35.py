"""Prepare the locked D3 cohort or export its completed paired C3 request."""
import argparse
import fcntl
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import tempfile

from guards import ROOT, check_local, c4_guard, job_folder
from launch_devfit_v34 import BASE, LATENT, OUT, SCRIPTS, WAVE, read_json, segments, sha, write_json
from package_c4 import build_source, unpack
from src.lanes.c4.baselines.v33_contract import canonical_hash, validate_fit

PANEL = OUT/'inputs/v35/d3_vocal_panel.json'
PILOT = OUT/'jobs/c4-v33-d3-p001-r2'
RESULT = 'c4-v35-d3/result.json'
REQUEST = OUT/'requests/v35_d3_vocal15_full.json'


def inputs():
    panel=read_json(PANEL)
    all_rows=[]
    header=None
    for part in segments(2):
        manifest=read_json(part['manifest'])
        current={k:v for k,v in manifest.items() if k!='rows'}
        if header is not None and header!=current:
            raise ValueError('Incompatible cohort input headers')
        header=current
        all_rows.extend(r for r in manifest['rows'] if r['vocal_panel'])
    actual=[dict(row_id=r['pair_id'],source_id=r['source_id']) for r in all_rows]
    sources=list(dict.fromkeys(r['source_id'] for r in all_rows))
    if (actual!=panel['rows'] or panel['source_ids']!=sources or len(sources)!=15 or
            len(actual)!=105 or any(sum(r['source_id']==s for r in actual)!=7 for s in sources)
            or set(sources).intersection(panel['pilot_outside_primary'])):
        raise ValueError('The primary panel must be all 15 new vocal sources, seven variants each')
    return panel,validate_fit(dict(header,rows=all_rows))


def prior_rows(path, config, panel):
    old=read_json(path)
    if (old['status']!='PARTIAL_CHECKPOINT' or old['all_pass'] or old['config_sha']!=config
            or not old['rows'] or len(old['rows'])>=panel['n_pairs']):
        raise ValueError('Expected an incomplete, compatible, nonempty D3 session')
    expected={r['row_id']:r['source_id'] for r in panel['rows']}
    rows=old['rows']
    if len({r['row_id'] for r in rows})!=len(rows):
        raise ValueError('Duplicate checkpoint row')
    for r in rows:
        if (expected.get(r['row_id'])!=r['source_id'] or set(r['outputs'])!=set(panel['arms'])
                or not r['kernel_ref'].split('/')[-1].startswith('sc203-c4-v35-d3-vocal15-')):
            raise ValueError('Unexpected prior D3 row')
    return rows


def prepare(owner,attempt,devices,previous):
    if attempt<1 or devices not in (1,2):
        raise ValueError('Invalid attempt or device count')
    name=f'c4-v35-d3-vocal15-r{attempt}'
    ref=owner+'/sc203-'+name
    c4_guard(owner,ref)
    folder=OUT/'jobs'/name
    if folder.exists():
        raise FileExistsError('Package already exists. Reconcile its ref before any save.')
    panel,manifest=inputs()
    pilot=unpack(PILOT/'run.py')
    files=dict(pilot['files'])
    for filename in ('v33_d3_worker.py','v35_d3_worker.py'):
        path=SCRIPTS/filename
        files[str(path)]=path.read_text()
    hashes={p:sha(body.encode()) for p,body in files.items()}
    old_job=read_json(PILOT/'manifest.json')
    old_result=read_json(PILOT/'collected'/old_job['result_path'])
    identity=dict(panel=panel,inputs=canonical_hash(manifest),files=hashes,
                  precision=old_result['separator_precision'])
    config=canonical_hash(identity)
    saved=[]
    revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    if previous is not None:
        saved=prior_rows(previous,config,panel)
    spec=dict(arm='D3',kernel_ref=ref,panel=panel,input_manifest=manifest,input_sha=identity['inputs'],
              split_sha=panel['split_lock_sha256'],source_hashes=hashes,config_sha=config,
              previous_rows=saved,devices=devices,timeout_s=14400,source_margin_s=1500,
              separator_precision=old_result['separator_precision'])
    source=build_source(files,spec,'v35_d3_worker')
    old_meta=read_json(PILOT/'kernel-metadata.json')
    pilot_inputs=set(read_json(BASE/'devfit_p001_delivery.json')['kernel_sources'])
    model_inputs=[k for k in old_meta['kernel_sources'] if k not in pilot_inputs]
    if not model_inputs or len(model_inputs)+len(pilot_inputs)!=len(old_meta['kernel_sources']):
        raise ValueError('Cannot distinguish historical waveform and model inputs')
    meta=dict(old_meta,id=ref,title=ref.split('/')[1],kernel_sources=[LATENT,*model_inputs])
    m=dict(account=owner,kernel_ref=ref,code_commit=revision,script_sha256=sha(source.encode()),
           status='PREPARED',created_utc=datetime.now(timezone.utc).isoformat(),start_utc=None,end_utc=None,
           authority=dict(phase='v35-d3',arm='D3',split='DEV_FIT'),study='C4',claim_id='D3',n_sources=15,
           result_path=RESULT,collect_paths=[RESULT],collect_roots=['c4-v35-d3'],timeout_s=spec['timeout_s'])
    staging=Path(tempfile.mkdtemp(dir='.qa/c4',prefix=name+'-'))
    (staging/'run.py').write_text(source)
    write_json(staging/'kernel-metadata.json',meta)
    write_json(staging/'manifest.json',m)
    staging.rename(folder)
    print(ref,len(manifest['rows']),'pairs;',len(saved),'already complete')


def score_request(folder):
    panel,_=inputs()
    result=read_json(folder/'collected'/RESULT)
    if (result['status']!='COMPLETE_C4_D3_V35' or not result['all_pass'] or result['failures']
            or result['kernel_ref'].split('/')[-1]!='sc203-'+folder.name):
        raise ValueError('Expected a completed D3 render')
    observed=[{'source_id':r['source_id'],'row_id':r['row_id']} for r in result['rows']]
    if observed!=panel['rows']:
        raise ValueError('Refusing a partial or reordered verdict panel')
    refs={}
    for i in range(2,9):
        part=read_json(BASE/f'devfit_p{i:03}_references.json')
        if part['split_lock_sha256']!=panel['split_lock_sha256']:
            raise ValueError('Different DEV_FIT release')
        refs.update({r['row_id']:r for r in part['items']})
    items=[]
    mounts=[WAVE,LATENT]
    for rendered in result['rows']:
        item=refs[rendered['row_id']]
        if item['vocal_label']!='vocal' or item['source_id']!=rendered['source_id']:
            raise ValueError('Source or vocal label differs')
        for role in ('C','X','S'):
            item['arms'][role]['kernel_ref']=LATENT
        if set(rendered['outputs'])!=set(panel['arms']):
            raise ValueError('D3 arm missing')
        for arm,pin in rendered['outputs'].items():
            item['arms'][arm]=dict(pin,kernel_ref=rendered['kernel_ref'])
        items.append(item);mounts.append(rendered['kernel_ref'])
    return dict(schema='c3-v33-devfit-v1',split='DEV_FIT',profile='full',gate_eligible=False,
                requested_harness_commit=read_json(BASE/'devfit_p002.json')['harness_commit'],
                split_lock_sha256=panel['split_lock_sha256'],candidate_arms=['S',*panel['arms']],
                kernel_sources=list(dict.fromkeys(mounts)),dataset_sources=[],n_sources=15,n_pairs=105,
                items=items,vocal_metric_pin=read_json(BASE/'d3_c3_vocal_metric_pin.json')['pin'],
                mix_metric=panel['mix_metric'],primary_vocal_metric=panel['vocal_metric'],
                bootstrap=panel['bootstrap'],decision_rule=panel['rule'],
                comparison='Paired changes relative to S. Average the seven complete variants within each '
                           'source, then weight 15 sources equally. Independent C3 recomputation before '
                           'external reporting. Keep the two-source pilot separate.')


def export_request(folder):
    request = score_request(folder)
    # A manual export and the collector may encounter the same completed job.
    with Path('.qa/c4/d3-v35-request.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if REQUEST.exists():
            if read_json(REQUEST) != request:
                raise FileExistsError('A different final panel request exists')
        else:
            write_json(REQUEST, request)
    return request


def hand_off_completed_render(folder, manifest):
    """Give C3 the complete locked panel once, including inherited outputs on resume."""
    from notify_lane import append
    from record_run import record

    path = folder / 'collected' / RESULT
    if manifest['status'] != 'COMPLETE' or not path.is_file():
        return False
    result = read_json(path)
    if result['status'] != 'COMPLETE_C4_D3_V35' or not result['all_pass']:
        return False
    if result['kernel_ref'] != manifest['kernel_ref']:
        raise ValueError('Collected D3 source differs from the job')
    request = export_request(folder)
    produced = [row for row in result['rows'] if row['kernel_ref'] == result['kernel_ref']]
    pairs = request['n_pairs']
    waveforms = sum(len(row['outputs']) for row in result['rows'])
    record(
        folder, 'D3-v35 trên panel vocal cố định', 'HTDemucs shifts=1 seed=0 và SM5 từng stem',
        'DEV_FIT15 vocal', f'{len(produced)} cặp mới trong phiên. Panel đủ {pairs} cặp và {waveforms} waveform.',
        claim_id='D3', n_sources=len({row['source_id'] for row in produced}),
        gpu_hours=round(result['gpu_h'], 6),
        gpu_hours_basis=f"Thời gian worker × {result['allocated_gpus']} T4 được cấp",
        preserve_result_details=True,
    )
    message = (
        f"C4 đã thu đủ {waveforms} waveform của {pairs} cặp trên {request['n_sources']} nguồn vocal "
        f"đã khóa trong C4-v35-001. Tệp {REQUEST.as_posix()} trong worktree lane-c4-baselines ghi "
        f"đường dẫn và SHA từng waveform. Ref cuối là {result['kernel_ref']}. Xin chấm SEP_SM và "
        "SEP_SM_V so với S theo Multi-Mel-SNR vocal của HTDemucs đã pin và Audiobox PQ của "
        "bản phối. Xin giao d3_joint.csv và d3_joint_sources.csv theo bootstrap và ngưỡng đã khóa, "
        "rồi tính lại từ đầu ra gốc trước khi C1 dùng kết quả cho báo cáo thầy."
    )
    append('C3', 'C4-v35-003', 'REQUEST', message)
    return True


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='action',required=True)
    make=sub.add_parser('prepare')
    make.add_argument('owner')
    make.add_argument('--attempt',type=int,default=1)
    make.add_argument('--devices',type=int,choices=[1,2],default=2)
    make.add_argument('--previous',type=Path)
    req=sub.add_parser('request')
    req.add_argument('folder',type=Path)
    args=parser.parse_args()
    check_local(ROOT)
    if args.action=='prepare':
        prepare(args.owner,args.attempt,args.devices,args.previous)
    else:
        request=export_request(job_folder(ROOT,args.folder))
        print(REQUEST,request['n_sources'],request['n_pairs'])
