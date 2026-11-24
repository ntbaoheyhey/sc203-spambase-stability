"""Run C1-100 using only the original embedding outputs and the published scalar table."""
import argparse
import csv
import io
import json
import math
import subprocess
from pathlib import Path

from devfit32_inputs_v34 import OUT, cohort
from kaggle_v34 import collect, program, submit


def baseline_quality_plan(lock,members):
    pin='5d7bccc572e9b440533d656a02041f423323bd38'
    prefix='outputs/lanes/c3/devfit32_v34/sc203-c3-v34-'
    def at(path):
        return subprocess.check_output(['git','show',pin+':'+prefix+path],text=True)
    reference=[]
    for slug,metric,plan_id in [
            ('reference32-r1','pq','1725cbc74794f29547821a65259e7ce2cedb701657d0ba4e619aa0586b4d6e53'),
            ('reference-visqol-resume-r1','visqol','39d484287d953bb1013c0303d6f023a86edbb9798d040130b9c40c6745cd384b')]:
        seen=set()
        for line in io.StringIO(at(slug+'/scores.jsonl')):
            row=json.loads(line)
            if row['arm']=='S' and row['component']==metric:
                k,sid,val=row['row_id'],row['source_id'],row['values'][metric]
                assert members[k]['source_id']==sid and row['plan_id']==plan_id and math.isfinite(val) and k not in seen
                seen.add(k);reference.append([k,sid,metric,val])
        assert len(seen)==196
    batches=[]
    for slug,arms,components in [
            ('post4-complements-r1',['POST'],['pq','visqol']),
            ('post-mid-pq-fast32-r1',['POST'],['pq']),
            ('dft0-pq-fast32-r1',['DFT0_SONIC'],['pq']),
            ('dft0-post-mid-extras32-resume-r1',['POST','DFT0_SONIC'],['visqol','clap'])]:
        manifest=json.loads(at(slug+'/result.json'))
        assert manifest['split_lock']==lock and manifest['status']=='COMPLETE' and manifest['complete']==manifest['requested']
        batches.append(dict(ref='vanthinhh/sc203-c3-v34-'+slug,arms=arms,components=components,
                            requested=manifest['requested'],plan_id=manifest['plan_id']))
    root='allarms-full32-r1/'
    published=[]
    for file in ('focus_scores.csv','fad32.csv'):
        for r in csv.DictReader(io.StringIO(at(root+file))):
            if r['arm'] not in ('POST','DFT0_SONIC') or r['reference']!='S':
                continue
            if file=='focus_scores.csv':
                if (r['stratum'],r['label'])!=('population','DEV_FIT32') or r['metric'] not in ('pq','visqol'):
                    continue
                r.update(n_sources=r['n'],scope=r['label'])
            else:
                if r['scope']!='DEV_FIT32':continue
                assert (r['status'],r['draws'],r['seed'])==('COMPLETE','10000','20261120')
                r['metric']='fad_clap'
            assert (r['n_sources'],r['n_pairs'])==('32','224')
            published.append({k:r[k] for k in ('arm','reference','scope','metric','mean','lo','hi','n_sources','n_pairs')})
    assert len(published)==6 and len({(r['arm'],r['metric']) for r in published})==6
    return dict(commit=pin,reference_scalars=reference,batches=batches,published=published)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('submit','collect'))
    parser.add_argument('owner')
    parser.add_argument('name')
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--resume')
    mode.add_argument('--baseline-quality',action='store_true',help='Recompute the six C1-144 paired POST and DFT0 quality contrasts')
    args=parser.parse_args()
    if args.action=='collect':
        table='baseline_quality_k4.csv' if args.baseline_quality else 'fad_k4.csv'
        collect(args.owner,args.name,{table},'fad_k4',OUT/'devfit32_v34'/args.name)
    else:
        lock,rows=cohort()
        refs=dict(batch='cementtttt/sc203-c3-v34-e3-reference-clap32-r1',
                  e2_reference='vanthinhh/sc203-c3-v33-reference28-full-r3',
                  e2_clean='vanthinhh/sc203-c3-v33-clean-clap-r1')
        spec=dict(lock=lock,rows=rows,**refs)
        kernels=list(refs.values())
        worker=Path('src/lanes/c3/fad_k4_v34.py')
        if args.baseline_quality:
            plan=baseline_quality_plan(lock,rows)
            spec['baseline_quality_k4']=plan
            spec['analysis_files']={p.name:p.read_text() for p in (worker,worker.with_name('baseline_quality_k4_v35.py'))}
            kernels.extend(r['ref'] for r in plan['batches'])
            worker=worker.with_name('refresh_devfit32_v34.py')
        else:
            spec['exploration']='vanthinhh/sc203-c3-v34-e3-reference-fad32-r1'
            kernels.append(spec['exploration'])
        if args.resume:
            if not args.resume.startswith(args.owner+'/sc203-c3-v34-fad-k4-'):
                parser.error('Expected a previous independent FAD K4 on the same account')
            spec['resume']=args.resume
            kernels.append(args.resume)
        submit(args.owner,args.name,program(worker,spec,'fad_k4'),kernels,timeout=43200)
