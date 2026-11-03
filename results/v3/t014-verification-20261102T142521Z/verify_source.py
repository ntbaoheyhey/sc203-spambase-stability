from pathlib import Path
from datetime import datetime, timezone
import csv, hashlib, json, os, re, shutil, subprocess, time
from msr_lab.provenance import run_directory, write_json
root=Path.cwd()
base=Path('.codex-orchestrator/verification/T014')
checkout=root/'.qa/t014-checkout'
paper=Path((base/'paper-dir.txt').read_text().strip())
visual=Path((base/'visual-dir.txt').read_text().strip())
out=Path('results/v3/t014-verification-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
fast=Path(str(out)+'-fast')
ready=Path(str(out)+'-readiness')
(base/'verification-dir.txt').write_text(str(out)+'\n')
env=dict(os.environ,PATH=str(root/'.venv/bin')+os.pathsep+os.environ['PATH'],PYTHON='python',PYTHONPATH='src',PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='4',MKL_NUM_THREADS='4')
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
exports=[]
def export(source,target):
    raw=source.read_bytes()
    saved=raw
    try: text=raw.decode()
    except UnicodeDecodeError: pass
    else:
        for prefix,replacement in [(str(checkout),'$CHECKOUT'),(str(root),'$REPO'),(str(Path.home()),'$HOME')]:
            text=text.replace(prefix,replacement)
        saved=text.encode()
    target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('xb') as f: f.write(saved)
    exports.append(dict(path=str(target),raw_sha256=hashlib.sha256(raw).hexdigest(),export_sha256=hashlib.sha256(saved).hexdigest(),changed=raw!=saved))
with run_directory(out,'PYTHONPATH=src python .codex-orchestrator/verification/T014/verify_source.py',kind='hostile_paper_review_acceptance',packages=['pytest','pytest-cov','ruff','python-docx']) as record:
    shutil.copyfile(__file__,out/'verify_source.py')
    commands=[
        ('final-check-fast',['sh','scripts/final_check.sh','--fast','--out',str(fast)],0),
        ('preflight',['python','scripts/v3/preflight.py','--out',str(ready)],2),
        ('paper-audit',['python','scripts/v3/check_paper.py'],0),
        ('claims',['python','scripts/v3/check_claims.py','paper/main.tex',str(paper/'report.vi.md')],0)]
    record['commands']=[]
    for label,cmd,expected in commands:
        start=time.perf_counter()
        raw=base/(label+'-source.log')
        with raw.open('x') as log:
            run=subprocess.run(cmd,cwd=checkout,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=900)
        elapsed=time.perf_counter()-start
        export(raw,out/(label+'.log'))
        record['commands'].append(dict(command=cmd,cwd='.qa/t014-checkout',exit_code=run.returncode,expected_exit_code=expected,elapsed_seconds=elapsed,log=label+'.log'))
        print(label,'exit',run.returncode,'seconds',elapsed,flush=True)
        assert run.returncode==expected
    for folder in [fast,ready]:
        folder.mkdir(parents=True,exist_ok=False)
        for f in sorted((checkout/folder).rglob('*')):
            if f.is_file(): export(f,folder/f.relative_to(checkout/folder))
    review=Path('docs/SELF_REVIEW.md').read_text()
    sections=re.findall(r'^## Reviewer [123].*?(?=^## |\Z)',review,re.M|re.S)
    scores=[int(re.search(r'Score: (\d+)/10',s).group(1)) for s in sections]
    rubric={r['id']:r['status'] for r in csv.DictReader((fast/'rubric_status.csv').open())}
    audit=json.loads((out/'paper-audit.log').read_text())
    publication=audit['publication']
    coverage=json.loads((fast/'coverage.json').read_text())['totals']['percent_covered']
    baseline=json.loads((base/'baseline.json').read_text())
    unchanged=all(sha(p)==h for p,h in baseline['files'].items())
    assertions={
        'three_distinct_reviews_scored_1_to_10':len(sections)==3 and len(set(scores))==3 and all(1<=s<=10 for s in scores),
        'each_has_concrete_weaknesses_and_questions':all('Concrete weaknesses:' in s and 'Questions to the authors:' in s for s in sections),
        'all_12_substantive_findings_disposed':all('| '+i+' |' in review for i in ['S1','S2','S3','S4','M1','M2','M3','M4','P1','P2','P3','P4']),
        'explicit_not_fixed_and_why':'## not fixed and why' in review,
        'current_report_hashes_bound':all(sha(paper/n) in review for n in ['main.tex','main.pdf','Bao_cao_MSR.docx','paper_values.csv']),
        'number_claim_and_limitation_checks_pass':audit['numbers_pass'] and audit['limitations_pass'] and not audit['unsupported_claims'],
        'pdf_build_and_all_page_visual_checks_pass':publication['pdf_build_pass'] and publication['citations_pass'] and publication['visual_qa_pass'],
        'measured_pages_and_unknown_cap_explicit':publication['pages']==4 and publication['page_limit'] is None and not publication['page_limit_pass'] and '4 PDF' in review and '4 rendered Word' in review,
        'original_blocker_unchanged':sha('docs/BLOCKERS.md')==baseline['blockers_sha256'],
        'old_scientific_ledger_identical':(paper/'paper_values.csv').read_bytes()==Path('results/v3/t010-paper-20261102T130738Z/paper_values.csv').read_bytes(),
        'all_baseline_tracked_results_preserved':unchanged,
        'queue_unchanged':sha('.codex-orchestrator/queue.json')==baseline['queue_sha256'],
        'coverage_at_least_90':coverage>=90}
    assert all(assertions.values()),assertions
    assert all(sha(root/p)==sha(checkout/p) for p in ['docs/SELF_REVIEW.md','paper/main.tex','paper/generated.json','templates/paper/main.tex.in','templates/paper/report.vi.md.in'])
    acceptance={'evaluated_commit':record['commit'],'task':'T014','criteria':[{'criterion':1,'status':'PASS','evidence':'docs/SELF_REVIEW.md','scores':scores},{'criterion':2,'status':'PASS','evidence':'docs/SELF_REVIEW.md, Disposition and not fixed and why','finding_ids':['S1','S2','S3','S4','M1','M2','M3','M4','P1','P2','P3','P4']},{'criterion':3,'status':'PASS','evidence':[str(paper/'build.json'),str(visual/'visual_qa.json'),str(out/'paper-audit.log'),str(out/'claims.log')],'pdf_pages':4,'word_pages':4,'page_limit':None,'page_compliance':'BLOCKED; original human action unchanged in docs/BLOCKERS.md'}],'checks':assertions,'software_status':'PASS','coverage_percent':coverage,'preserved_tracked_result_files':len(baseline['files']),'rubric':rubric,'research_status':'CHƯA DONE','all_pass_claimed':False,'new_inference':False,'test_consumed':False,'automated_self_review_flag':publication['self_review_pass'],'automation_note':'Existing checker does not validate self-review content; manual checks above are separate and do not change J.','regression_scope':'Required regressions read historical pilot-test CSVs; no new test audio or inference.'}
    write_json(out/'acceptance_check.json',acceptance)
    write_json(out/'preserved_files_before.json',baseline['files'])
    write_json(out/'preserved_files_after.json',{p:sha(p) for p in baseline['files']})
    with (out/'preserved-files.diff').open('x') as log:
        diff=subprocess.run(['diff','-u',str(out/'preserved_files_before.json'),str(out/'preserved_files_after.json')],stdout=log)
    assert diff.returncode==0
    write_json(out/'log_exports.json',exports)
    record.update(task_acceptance='PASS',coverage_percent=coverage,research_status='CHƯA DONE',inference_executed=False,test_consumed=False,output_paths=[str(out),str(fast),str(ready)])
    print('Acceptance PASS; research CHƯA DONE:',json.dumps(rubric),flush=True)
print(out)
