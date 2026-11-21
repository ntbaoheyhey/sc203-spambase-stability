"""Pack scalar worker results for C1-146 and collect the two T4 cost tables."""
import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
from pathlib import Path

from kaggle_v34 import OUTPUT, collect, program, submit

C2 = '42eb71dbfa68bf430a00efe6f7a508f742b2b1c9'
C4 = 'b7cff05a20e2f24f502bd2cb0e67373c9e4ca6d5'


def at(pin, path):
    return subprocess.check_output(['git','show',f'{pin}:{path}'])


def preflight_count(folder, manifest, owner):
    # C2 retains the API log outside Git and records its digest in the versioned manifest.
    try:
        raw = (Path('../lane-c2-method-b')/folder/'kernel.log').read_bytes()
    except FileNotFoundError:
        from guard_c3 import guard
        from kaggle_access import authenticate, output_pages
        guard(owner)
        logs = (page.log or '' for page in output_pages(authenticate(owner),manifest['kernel_ref']))
        raw = re.sub(r'https?://\S+','[URL]','\n'.join(logs)).encode()
    if hashlib.sha256(raw).hexdigest() != manifest['remote_log']['sha256']:
        raise ValueError('Device log does not match the manifest for '+manifest['kernel_ref'])
    pages = raw.decode()
    decoder = json.JSONDecoder()
    devices = set()
    while pages.strip():
        page,end = decoder.raw_decode(pages.lstrip())
        pages = pages.lstrip()[end:]
        for entry in page:
            data = entry.get('data','').strip()
            if data.startswith('{') and 'IAD_GPU_PREFLIGHT' in data:
                event = json.loads(data)
                if event.get('event')=='IAD_GPU_PREFLIGHT':
                    devices.add((event['device_count'],tuple(event.get('devices',[]))))
    if len(devices)!=1:
        raise ValueError('Ambiguous GPU allocation for '+manifest['kernel_ref'])
    count,names = devices.pop()
    if len(names)!=count or any('T4' not in name for name in names):
        raise ValueError('Unexpected device model for '+manifest['kernel_ref'])
    return count


def prepare(owner):
    jobs = []
    for pin,lane,variants in [(C2,'c2',('prompt-vocal','no-prompt','no-vocal')),(C4,'c4',('D3',))]:
        base = Path('outputs/lanes')/lane
        ledger = csv.DictReader(io.StringIO(at(pin,base/'RUNS.csv').decode()))
        reported = {r['kaggle_ref']:float(r['gpu_hours']) for r in ledger if r.get('kaggle_ref') and r['gpu_hours']}
        for variant in variants:
            prefix = 'c2-v34-r2-'+variant
            n_train = {'prompt-vocal':3,'no-prompt':2,'no-vocal':1,'D3':0}[variant]
            attempts = [prefix+'-train-r'+str(i) for i in range(1,n_train+1)]
            render = 'c4-v35-d3-vocal15-r1' if lane=='c4' else prefix+'-fit32-r1'
            train_refs = []
            for job in [*attempts,render]:
                folder = base/'jobs'/job
                manifest = json.loads(at(pin,folder/'manifest.json')) if lane=='c2' else {}
                path = folder/'collected'/manifest.get('result_path','c4-v35-d3/result.json')
                result = json.loads(at(pin,path))
                ref = manifest['kernel_ref'] if lane=='c2' else result['kernel_ref']
                row = dict(variant=variant,ref=ref,source_commit=pin,result_path=path.as_posix(),
                           status=result['status'],wall_s=result['wall_s'],reported_gpu_hours=reported[ref])
                if job in attempts:
                    meta = json.loads(at(pin,folder/'kernel-metadata.json'))
                    parents = [r for r in meta['kernel_sources'] if r in train_refs]
                    failed = result['status']=='ERROR_GPU_ALLOCATION'
                    count = preflight_count(folder,manifest,owner) if failed else result['allocated_gpus']
                    if failed and (count or result['stage']!='GPU_PREFLIGHT' or result['train_steps']):
                        raise ValueError('Allocation failure after training started')
                    row.update(phase='TRAIN',allocated_gpus=count,step_end=result.get('step',0),
                               n_sources=result.get('sources',0),resume_refs=parents)
                    if failed:
                        row['device_log_sha256'] = manifest['remote_log']['sha256']
                    train_refs.append(ref)
                else:
                    request_name = ('v35_d3_vocal15_full.json' if lane=='c4' else
                                    'v34_r2_'+variant.replace('-','_')+'_devfit32_full.json')
                    request = json.loads(at(pin,base/'requests'/request_name))
                    arms = result['arms'] if lane=='c4' else request['candidate_arms']
                    assert set(arms)<=set(request['candidate_arms'])
                    clips = [[r['row_id'],r['source_id'],r['clip_start'],r['clip_end'],
                              [a for a in arms if a in r['arms']]] for r in request['items']]
                    if lane=='c2':
                        count = preflight_count(folder,manifest,owner)
                        assert result['render_devices']==count and result['status']=='COMPLETE_IAD_RENDER'
                        assert sum(s['n_outputs'] for s in result['segments'])==result['n_rows']
                        n_pairs,n_outputs = result['n_pairs'],result['n_rows']
                        row['device_log_sha256'] = manifest['remote_log']['sha256']
                    else:
                        assert result['all_pass'] and result['training_steps']==0 and not result['failures']
                        assert {r['row_id'] for r in result['rows']}=={r[0] for r in clips}
                        assert all(set(r['outputs'])==set(arms) for r in result['rows'])
                        count = result['allocated_gpus']
                        n_pairs,n_outputs = len(result['rows']),sum(len(r['outputs']) for r in result['rows'])
                    row.update(phase='RENDER',allocated_gpus=count,n_sources=result['n_sources'],
                               n_pairs=n_pairs,n_outputs=n_outputs,clips=clips,arms=arms)
                jobs.append(row)
    return dict(jobs=jobs)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('submit','collect'))
    parser.add_argument('owner')
    parser.add_argument('name')
    args=parser.parse_args()
    if args.action=='collect':
        collect(args.owner,args.name,{'cost_attempts.csv','cost_t4.csv'},'k4',OUTPUT/args.name)
    else:
        worker=Path('src/lanes/c3/batch_cost_v35.py')
        submit(args.owner,args.name,program(worker,prepare(args.owner),'k4'),timeout=900)
