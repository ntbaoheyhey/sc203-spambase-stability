"""Assemble one C3 request from existing renders, retaining per-arm source notebooks."""
import argparse
from pathlib import Path
import subprocess
import json

from guards import ROOT, check_local, job_folder
from launch_devfit_v34 import BASE, OUT, WAVE, LATENT, focus_parts, read_json, segments

SCORER = 'aa1b21ce3106d75e6d771af9cf671dc9d2008ecc'
C2_REFERENCE_PIN = '1dd0b5c401bbfc6281997ce9b2f57cf546b3ca55'
FIRST_LATENT = 'vanthinhh/sc203-c3-v33-latent-fit4-r1'


def build(folder, midpoints=None):
    job=read_json(folder/'manifest.json')
    result=read_json(folder/'collected'/job['result_path'])
    if job['status']!='COMPLETE' or not result['all_pass'] or result['kernel_ref']!=job['kernel_ref']:
        raise ValueError('A completed C4 render is required')
    arm=result['arm']
    new_label={'DFT0':'DFT0_SONIC','POST':'POST','FOCUS':'DEEPAFX_ST_EQ'}[arm]
    primary='outputs/lanes/c2/requests/v34_e3_iad_devfit32_full.json'
    # C/X and the scoring record come directly from the full shared waveform stage.
    shared=json.loads(subprocess.check_output(['git','show',C2_REFERENCE_PIN+':'+primary]))
    canonical={r['row_id']:r for r in shared['items']}
    items={}
    mounts=[WAVE,FIRST_LATENT,LATENT]
    arms=['S',new_label]
    for i in range(1,9):
        if arm=='POST':
            part=read_json(OUT/'requests'/f'v33_blend_m1_p{i:03}_full.json')
            arms=part['candidate_arms']+['POST']
            blend_ref=part['renderer']['kernel_ref']
            mounts.append(blend_ref)
        else:
            part=read_json(BASE/f'devfit_p{i:03}_references.json')
        latent_ref=FIRST_LATENT if i==1 else LATENT
        for item in part['items']:
            key=item['row_id']
            data=canonical[key]
            item['reference_record']=data['reference_record']
            for role in ('C','X'):
                item['arms'][role]=dict(data['arms'][role],kernel_ref=WAVE)
            item['arms']['S']['kernel_ref']=latent_ref
            if arm=='POST':
                for label in set(arms)-{'S','X','POST'}:
                    item['arms'][label]['kernel_ref']=blend_ref
            items[key]=item
    if arm=='POST':
        for i in range(1,5):
            part=read_json(OUT/'requests'/f'v33_post_p{i:03}_full.json')
            ref=part['renderer']['kernel_ref']
            mounts.append(ref)
            for r in part['items']:
                items[r['row_id']]['arms']['POST']=dict(r['arms']['POST'],kernel_ref=ref)
    for r in result['rows']:
        item=items[r['row_id']]
        if item['source_id']!=r['source_id'] or new_label in item['arms']:
            raise ValueError('Duplicate or mismatched render '+r['row_id'])
        item['arms'][new_label]=dict(r['output'],kernel_ref=r['kernel_ref'])
        mounts.append(r['kernel_ref'])
    if arm=='POST':
        if midpoints is None:
            raise ValueError('The combined request requires the midpoints on DEV_FIT32')
        midpoint_job=read_json(midpoints/'manifest.json')
        mid=read_json(midpoints/'collected'/midpoint_job['result_path'])
        if (midpoint_job['status']!='COMPLETE' or mid['status']!='COMPLETE_C4_BLEND_MIDPOINTS'
                or not mid['all_pass'] or mid['n_outputs']!=1120 or mid['kernel_ref']!=midpoint_job['kernel_ref']):
            raise ValueError('Incomplete blend midpoints')
        labels=[f'BLEND_A{a:03}' for a in mid['hundredths']]
        for row in mid['rows']:
            target=items[row['row_id']]
            if row['source_id']!=target['source_id'] or set(row['outputs'])!=set(labels):
                raise ValueError('Midpoint source or arm mismatch')
            for label,pin in row['outputs'].items():
                target['arms'][label]=dict(pin,kernel_ref=mid['kernel_ref'])
        mounts.append(mid['kernel_ref'])
        arms.extend(labels)
    expected=[i for p in (focus_parts() if arm=='FOCUS' else segments(1)) for i in p['ids']]
    rows=[items[i] for i in expected]
    if len(set(expected))!=len(rows) or any(set(r['arms'])!={'C','X',*arms} for r in rows):
        raise ValueError('Incomplete paired arm coverage')
    request=dict(schema='c3-v33-devfit-v1',split='DEV_FIT',profile='full',gate_eligible=False,
                requested_harness_commit=SCORER,split_lock_sha256=shared['split_lock_sha256'],
                candidate_arms=arms,kernel_sources=list(dict.fromkeys(mounts)),dataset_sources=[],
                n_sources=len({r['source_id'] for r in rows}),n_pairs=len(rows),items=rows,
                requested_statistics='Use existing scores. Equal-source paired fidelity and PQ, FAD-CLAP, KL, '
                    'vocal endpoint and type metrics. Report observed counts, missingness and pointwise CI95. '
                    'DFT0 practical pairs with E3 for the G1 power calculation on DEV_FIT only.')
    if arm=='POST':
        request['blend_alpha']={'S':0,'X':1,**{f'BLEND_{i:02}':i/10 for i in range(1,10)},
                                **{name:a/100 for name,a in zip(labels,mid['hundredths'])}}
    return request


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--midpoints',type=Path)
    args=parser.parse_args()
    check_local(ROOT)
    folder=job_folder(ROOT,args.folder)
    request=build(folder,job_folder(ROOT,args.midpoints) if args.midpoints else None)
    arm=read_json(folder/'manifest.json')['authority']['arm'].lower()
    output=OUT/'requests'/f'v34_{arm}_full.json'
    body=json.dumps(request,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n'
    if output.exists() and output.read_text()!=body:
        raise FileExistsError('A different request already exists')
    output.write_text(body)
    print(output,request['n_sources'],request['n_pairs'],request['candidate_arms'])
