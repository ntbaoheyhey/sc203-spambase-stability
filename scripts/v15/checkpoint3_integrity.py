"""Read-only integrity and provenance checks before the next authorized push."""
from common import *


def main():
    ctx = launch('checkpoint3-integrity','scripts/v15/checkpoint3_integrity.py',device='local-audit')
    gate = read(OUT/'run-gate-20261107T234821Z.json')
    locks = [dict(path=p['path'],sha256=sha(p['path']),expected=p['expected']) for p in gate['locks']]
    assert all(p['sha256']==p['expected'] for p in locks)
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='research-v5-panel'
    subprocess.run(['git','merge-base','--is-ancestor','6f1df45','HEAD'],check=True)
    protected = subprocess.check_output(['git','ls-tree','-r','--name-only','6f1df45',
        'docs/v14/monday','output/pdf/sc203_monday_v14_final.pdf'],text=True).splitlines()
    assert all(sha(p)==hashlib.sha256(subprocess.check_output(['git','show','6f1df45:'+p])).hexdigest() for p in protected)
    prefixes = []
    for p in [Path('registry/runs.jsonl'),Path('registry/v14-runs.jsonl'),REGISTRY]:
        old = subprocess.check_output(['git','show','HEAD:'+str(p)])
        assert p.read_bytes().startswith(old), p
        prefixes.append({'path':str(p),'append_only_vs_head':True})
    rows = [json.loads(line) for line in REGISTRY.read_text().splitlines() if line.strip()]
    assert len(rows)==len({r['run_id'] for r in rows})
    superseded = {(r['supersedes'],p['path']) for r in rows if r.get('supersedes') for p in r.get('superseded_artifacts',[])}
    cache, errors, count = {}, [], 0
    for r in rows:
        for p in r.get('artifacts',[])+r.get('metrics',[]):
            if (r['run_id'],p['path']) in superseded:
                continue
            if p['path'] not in cache:
                cache[p['path']] = sha(p['path']) if Path(p['path']).is_file() else None
            count += 1
            if cache[p['path']] != p['sha256']:
                errors.append({'run_id':r['run_id'],'path':p['path'],'actual':cache[p['path']],'expected':p['sha256']})
    launch_hash_differences = []
    for path in sorted(OUT.glob('*-launch.json')):
        r = read(path)
        if 'script' not in r or 'script_sha256_at_launch' not in r:
            continue
        actual = sha(r['script'])
        if actual != r['script_sha256_at_launch']:
            launch_hash_differences.append({'receipt':str(path),'script':r['script'],
                'launch_sha256':r['script_sha256_at_launch'],'current_sha256':actual})
    assert not errors, errors
    assert not launch_hash_differences, launch_hash_differences
    result = {'utc':now(),'status':'PASS','head':ctx['commit_sha'],'locks':locks,
        'monday_files_preserved':len(protected),'registry_pins_checked':count,
        'registry_errors':errors,'registry_append_only':prefixes,
        'launch_script_hash_differences':launch_hash_differences,'stop':False,
        'new_s1_or_mps_permission':False,'new_gpu_submission_this_resume':False,'final_z':False,
        'scoring_receipt':artifact(OUT/'second-model/apollo-t4-results/Apollo_T4-complete.json'),
        'statistics_receipt':artifact(OUT/'statistics-second-t4-complete/result.json'),
        'addendum_qa':artifact(DOCS/'monday_addendum/QA_CHECK.json'),
        'prior_test_resolution':'Full suite: 305 passed, 2 failed from missing child PYTHONPATH; both passed under PYTHONPATH=src. Remote SDK tests separately passed. No scientific thresholds changed.',
        'test_evidence':[artifact(OUT/name) for name in ['resume2-full-tests-result.json','resume2-pareto-env-check-result.json','resume2-dataset-tests-result.json','resume2-kaggle-offline-tests-result.json','resume-listening-integrity-tests-result.json']],
        'network_this_resume':[
            {'operation':'Kaggle read/status/output download/quota','command':'KAGGLE_CONFIG_DIR=<HOME>/.config/sc203 .qa/v15-remote/bin/python scripts/v15/reconcile_apollo_allocator.py','receipt':str(OUT/'second-model/gpu-attempt-a2/reconcile-20261108T015805Z/result.json')},
            {'operation':'GitHub get_pr_info','repository':'ntbaoheyhey/sc203-spambase-stability','pr':4,'receipt':str(OUT/'resume3-pr-read-correction.json')},
            {'operation':'Codex attach existing PR artifact','url':'https://github.com/ntbaoheyhey/sc203-spambase-stability/pull/4'},
            {'operation':'Artifact operation marker','kind':'create','format':'pdf','expected_count':1,'successful_calls':1}
        ]}
    put(OUT/'checkpoint3-integrity.json',result)
    record(ctx,'v15_checkpoint3_integrity',[OUT/'checkpoint3-integrity.json'],status='complete')
    print(json.dumps({'status':'PASS','registry_pins':count,'launch_hash_differences':0,'monday_files':len(protected)}))


if __name__ == '__main__':
    main()
