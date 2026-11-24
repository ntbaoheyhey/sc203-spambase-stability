"""Bind existing small timing records; no local scientific computation."""
import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from a_budget import load
from prepare_ear_pair import sha, verified
from prepare_t0 import unpack


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--tests',action='store_true')
    parser.add_argument('--label',default='snapshot1')
    args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert args.label and all(c.isalnum() or c=='-' for c in args.label)
    base=unpack(Path('outputs/v25/jobs/a-importance-tests-r1/run.py'))
    runtime_proof,pm,rt=verified('a-importance-runtime-r3','importance-runtime/result.json')
    assert rt==base['spec']['runtime'] and pm['account']=='cementtttt'
    files={name:Path(path).read_text() for name,path in {
        'a_runtime_stats.py':'scripts/v25/a_runtime_stats.py','a_runtime_worker.py':'scripts/v25/a_runtime_worker.py',
        'test_a_runtime.py':'tests/v25/test_a_runtime.py','runlog.py':'src/v25/engine/runlog.py'}.items()}
    for name,source in files.items():ast.parse(source,filename=name)
    job='a-analysis-runtime-'+('tests' if args.tests else args.label)+'-r1'
    owner=pm['account'];ref=owner+'/sc203-v25-'+job
    spec=dict(job=job,account=owner,kernel_ref=ref,tests_only=args.tests,runtime=rt,
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    inputs=[dict(ref=str(p),sha256=sha(p)) for p in [runtime_proof,Path('docs/v25/learn/A_RUNTIME.md')]]
    if not args.tests:
        proof,tm,tests=verified('a-analysis-runtime-tests-r1','a-runtime/result.json')
        assert tests['all_pass'] and tests['tests']==8
        assert tm['source_hashes']==spec['source_hashes']
        inputs.append(dict(ref=str(proof),sha256=sha(proof)))
        budget=load();projection=budget['plan']
        cohort_path=Path('outputs/v25/cohorts/a_train64.json');cohort=json.loads(cohort_path.read_text())
        matrix_path=Path('outputs/v25/cohorts/a_configs_requested.json');matrix=json.loads(matrix_path.read_text())
        projection_path=Path('outputs/v25/jobs/a-projection-r1/collected/a-projection/result.json')
        assert sha(projection_path)==budget['projection_sha256']
        assert len(matrix['configs'])==len(projection['configs'])==62
        assert all(c['n_selected']==64 for c in projection['configs'])
        sources=cohort['source_ids'];assert len(sources)==len(set(sources))==64
        items={r['id']:r for r in cohort['rows']}
        rows=[];sessions=[]
        jobs=[('a-pilot-lquangnhtt-r1','pilot')]
        excluded=[]
        for allocation in budget['paths']:
            am=json.loads(allocation.read_text())
            if am['status']!='COMPLETE':continue
            if am['result_path']=='a-inference/result.json':
                assert am['config_ids']
                jobs.append((allocation.parent.name,'sweep'))
            else:
                assert am['result_path']=='a-codec/result.json' and am['config_ids']==[]
                cp,_,cr=verified(allocation.parent.name,'a-codec/result.json')
                assert cr['status']=='COMPLETE_A_CODEC_CONTROLS'
                excluded.append(dict(job=allocation.parent.name,result_sha256=sha(cp),
                    reason='V/Cv controls are not one of the 62 inference configurations'))
        for source_job,origin in jobs:
            path,manifest,result=verified(source_job,'a-inference/result.json')
            assert result['cohort_sha256']==sha(cohort_path) and result['matrix_sha256']==sha(matrix_path)
            if origin=='pilot':assert sha(path)==projection['pilot_result_sha256']
            inputs.append(dict(ref=str(path),sha256=sha(path)))
            accepted=0;worker_models={}
            for rank in [0,1]:
                candidate=path.parent/f'worker{rank}.json'
                if candidate.exists():
                    wp,_,worker=verified(source_job,f'a-inference/worker{rank}.json')
                    inputs.append(dict(ref=str(wp),sha256=sha(wp)))
                    worker_models[str(rank)]=worker['model_load_s']
            for index,r in enumerate(result['rows']):
                if origin=='pilot':
                    matches=[c for c in projection['configs'] if c['params']==r['params'] and
                        c['reused'].get(r['item_id'])==dict(file=r['file'],sha256=r['sha256'])]
                    if not matches:continue
                    assert len(matches)==1
                else:
                    assert r['config_id'] in manifest['config_ids']
                assert items[r['item_id']]['source_id']==r['source_id']
                record=r['record']
                rows.append(dict(config_id=r['config_id'],params=r['params'],item_id=r['item_id'],source_id=r['source_id'],
                    official_split=items[r['item_id']]['official_split'],origin=origin,file=r['file'],sha256=r['sha256'],
                    result_sha256=sha(path),source_job=source_job,kernel_ref=manifest['kernel_ref'],result_row_index=index,
                    run_id=record['run_id'],engine_wall_s=record['wall_s'],load_s=record['timings']['load_s'],export_s=r['export_s']))
                accepted+=1
            sessions.append(dict(source_job=source_job,kernel_ref=manifest['kernel_ref'],origin=origin,
                session_wall_s=result['wall_s'],total_session_outputs=result['n_items'],selected_runtime_rows=accepted,
                cumulative_model_load_s_by_worker=worker_models or None,
                note='Session includes both concurrent workers and all original outputs; cumulative load may include lazy load'))
        spec.update(rows=rows,sessions=sessions,configs=matrix['configs'],cohort_rows=cohort['rows'],source_ids=sources,
            projection=projection,cohort_sha256=sha(cohort_path),matrix_sha256=sha(matrix_path),projection_sha256=sha(projection_path))
        inputs.extend(dict(ref=str(p),sha256=sha(p)) for p in [cohort_path,matrix_path,projection_path])
    source=Path('outputs/v25/jobs/a-importance-tests-r1/run.py').read_text()
    begin=source.index('BLOB="')+6;end=source.index('"',begin)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source=source[:begin]+blob+source[end:]
    marker='    from runlog import append_run,FIELDS\n'
    source=source[:source.index(marker)]+'    from a_runtime_worker import main\n    main(b[\'spec\'])\n'
    ast.parse(source);assert len(source.encode())<1_000_000
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(source)
    metadata=json.loads(Path('outputs/v25/jobs/a-importance-tests-r1/kernel-metadata.json').read_text())
    metadata.update(id=ref,title='SC203 v25 '+job)
    manifest=dict(account=owner,kernel_ref=ref,code_commit=spec['code_commit'],inputs=inputs,
        source_hashes=spec['source_hashes'],script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=1200,attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='a-runtime/result.json',collect_roots=['a-runtime'])
    if not args.tests:manifest['excluded_non_config_jobs']=excluded
    for name,value in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(job,'PREPARED',len(spec.get('rows',[])),'timing rows; no local statistics')


if __name__=='__main__':main()
