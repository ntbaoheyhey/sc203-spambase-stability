"""Bind all 40 joint summaries and their original per-item timing metadata."""
import argparse
import ast
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from prepare_ear_pair import verified,sha
from prepare_t0 import unpack
from a_budget import load
from a_cutoff import require_joint_cutoff
from a_score_identity import verified_rows,projection_aliases


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--label',default='full40-r1');args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    proof,pm,tests=verified('a-importance-tests-r1','importance-tests/result.json')
    assert tests['all_pass'] and tests['tests']==7
    assert pm['source_hashes']['a_importance_stats.py']==sha('scripts/v25/a_importance_stats.py')
    base=unpack(Path('outputs/v25/jobs/a-importance-tests-r1/run.py'))
    summaries={};inputs=[dict(ref=str(proof),sha256=sha(proof))]
    matrix_path=Path('outputs/v25/cohorts/a_configs_requested.json');matrix=json.loads(matrix_path.read_text())
    cohort_path=Path('outputs/v25/cohorts/a_train64.json');cohort=json.loads(cohort_path.read_text())
    expected={f'J{i:02d}' for i in range(40)}
    # The R1 cutoff concerns completed scoring, not the later analysis date.
    cutoff_proof,cm,ct=verified('dispatch-io-tests-r3','dispatch-io-tests/result.json')
    assert ct['all_pass'] and ct['tests']==30
    for name,path in [('a_cutoff.py','scripts/v25/a_cutoff.py'),
                      ('test_a_cutoff.py','tests/v25/test_a_cutoff.py')]:
        assert cm['source_hashes'][name]==sha(path)
    inputs.append(dict(ref=str(cutoff_proof),sha256=sha(cutoff_proof)))
    score_rows=[];score_hashes=set();cohort_items={r['id']:r for r in cohort['rows']}
    for path in sorted(Path('outputs/v25/jobs').glob('*/manifest.json')):
        m=json.loads(path.read_text());result=path.parent/'collected/a-score/result.json'
        if m['status']!='COMPLETE' or not result.exists():continue
        result,m,r=verified(path.parent.name,'a-score/result.json')
        assert r['status']=='COMPLETE_A_SCORE' and r['official_split']=='train' and not r['fresh_test_accessed']
        assert r['cohort_sha256']==sha(cohort_path) and r['matrix_sha256']==sha(matrix_path)
        # verified() parses one JSON object; per_item is newline-delimited JSON.
        table=path.parent/'collected/a-score/per_item.jsonl'
        assert any(o['path']==str(table) and o['sha256']==sha(table) for o in m['outputs'])
        assert sha(table)==r['per_item_sha256']
        assert sha(path.parent/'run.py')==m['script_sha256']
        entries=unpack(path.parent/'run.py')['spec']['entries']
        aliases=[]
        if path.parent.name=='a-score-pilot-r1':
            _,_,projection=verified('a-projection-r1','a-projection/result.json')
            aliases=projection_aliases(entries,projection)
        raw=[json.loads(line) for line in table.read_text().splitlines()]
        assert len(raw)==r['n_rows']
        identity=verified_rows(raw,entries,cohort_items,aliases)
        relevant=[row for row in identity if row['config_id'] in expected]
        if not relevant:continue
        result_hash,table_hash=sha(result),sha(table)
        score_hashes.add((result_hash,table_hash))
        for row in relevant:
            score_rows.append(dict(config_id=row['config_id'],source_id=row['source_id'],
                score_job=path.parent.name,official_split='train',collected_utc=m['end_utc'],
                result_sha256=result_hash,table_sha256=table_hash))
        inputs.extend(dict(ref=str(q),sha256=sha(q)) for q in [result,table,path])
    cutoff=require_joint_cutoff(score_rows,cohort['source_ids'])
    analysis_paths=list(Path('outputs/v25/jobs').glob('a-analysis-*/manifest.json'))+list(Path('outputs/v25/jobs').glob('a-ofat-*/manifest.json'))
    for path in sorted(analysis_paths):
        analysis_root='a-ofat' if path.parent.name.startswith('a-ofat-') else 'a-analysis'
        m=json.loads(path.read_text());result=path.parent/'collected'/analysis_root/'result.json'
        if m['status']!='COMPLETE' or not result.exists():continue
        result,m,r=verified(path.parent.name,analysis_root+'/result.json')
        assert r['official_split']=='train' and r['cohort_sha256']==sha(cohort_path) and r['matrix_sha256']==sha(matrix_path)
        assert sha(path.parent/'run.py')==m['script_sha256']
        analysis_pins=unpack(path.parent/'run.py')['spec']['score_pins']
        # Earlier completed analysis did not repeat the pins in result.json;
        # its hash-verified original package remains the input binding.
        if 'score_inputs' in r:
            assert {(p['result_sha256'],p['table_sha256']) for p in analysis_pins}=={
                (p['result_sha256'],p['table_sha256']) for p in r['score_inputs']}
        for cid in set(r['complete_configs'])&expected:
            contributing=[p for p in analysis_pins if any(e['config_id']==cid for e in p['entries'])]
            assert contributing and all((p['result_sha256'],p['table_sha256']) in score_hashes
                                        for p in contributing)
            p,_,s=verified(path.parent.name,analysis_root+'/'+cid+'.json')
            if cid in summaries:assert summaries[cid]['absolute']==s['absolute']
            summaries[cid]=s;inputs.append(dict(ref=str(p),sha256=sha(p)))
    assert set(summaries)==expected,f'Full importance requires 40/40 joint configurations; available={len(summaries)}'
    timings={cid:[] for cid in expected}
    for path in load()['paths']:
        m=json.loads(path.read_text())
        if m['status']!='COMPLETE':continue
        if not expected.intersection(m['config_ids']):continue
        result,_,r=verified(path.parent.name,'a-inference/result.json')
        assert r['cohort_sha256']==sha(cohort_path) and r['matrix_sha256']==sha(matrix_path)
        for row in r['rows']:
            if row['config_id'] not in expected:continue
            assert row['source_id'] in cohort['source_ids']
            timings[row['config_id']].append(dict(source_id=row['source_id'],item_id=row['item_id'],params=row['params'],
                engine_wall_s=row['record']['wall_s'],run_id=row['record']['run_id'],audio_sha256=row['sha256'],official_split='train'))
        inputs.append(dict(ref=str(result),sha256=sha(result)))
    assert all(len(v)==len({r['source_id'] for r in v})==64 for v in timings.values())
    files={n:base['files'][n] for n in ['a_importance_stats.py','runlog.py']}
    files['a_importance_worker.py']=Path('scripts/v25/a_importance_worker.py').read_text()
    for name,source in files.items():ast.parse(source,filename=name)
    job='a-importance-'+args.label;owner=pm['account'];ref=owner+'/sc203-v25-'+job
    assert all(c.isalnum() or c=='-' for c in args.label)
    spec=dict(job=job,account=owner,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        runtime=base['spec']['runtime'],summaries=summaries,timings=timings,matrix=matrix,source_ids=cohort['source_ids'],
        cohort_sha256=sha(cohort_path),matrix_sha256=sha(matrix_path),
        scoring_cutoff_evidence=cutoff,
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    source=Path('outputs/v25/jobs/a-importance-tests-r1/run.py').read_text()
    begin=source.index('BLOB="')+6;end=source.index('"',begin)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source=source[:begin]+blob+source[end:]
    marker="    from runlog import append_run,FIELDS\n"
    source=source[:source.index(marker)]+"    from a_importance_worker import main\n    main(b['spec'])\n"
    ast.parse(source);assert len(source.encode())<1_000_000
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(source)
    metadata=json.loads(Path('outputs/v25/jobs/a-importance-tests-r1/kernel-metadata.json').read_text())
    metadata.update(id=ref,title='SC203 v25 '+job)
    manifest=dict(account=owner,kernel_ref=ref,code_commit=spec['code_commit'],inputs=inputs,
        source_hashes=spec['source_hashes'],script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=7200,attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='a-importance/result.json',collect_roots=['a-importance'])
    manifest['scoring_cutoff_evidence']=cutoff
    for name,row in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:
        (folder/name).write_text(json.dumps(row,indent=2)+'\n')
    print(job,'PREPARED; 40 joint x64TRAIN; no local statistics')


if __name__=='__main__':main()
