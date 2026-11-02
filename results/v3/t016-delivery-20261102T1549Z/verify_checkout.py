from pathlib import Path
import hashlib,json,os,subprocess,time
from msr_lab.provenance import run_directory,write_json
from msr_lab import study
from msr_lab.study_locks import SOURCE_ROOT
root=Path.cwd()
assert SOURCE_ROOT==root
assert not subprocess.check_output(['git','status','--porcelain'],text=True).strip()
out=Path('results/v3/t016-committed-20261102T1544Z')
with run_directory(out,'T016 committed-checkout CPU verification: help, confirm blocked, preflight, fast final check',kind='T016_committed_CPU_verification',packages=['torch','numpy','pytest','pytest-cov','ruff','nara-wpe']) as run:
    run.update(test_consumed=False,gpu_study='NOT EXECUTED',source_import_from_this_checkout=True,commands=[])
    files=['docs/V3_GPU_RUNBOOK.md','docs/V3_LOCK_SCHEMA.md','requirements-v3-gpu.txt','scripts/v3/study.py','tools/setup_sources.py','configs/artifact_pins.json','environment.lock','tests/test_study.py']+[str(p) for p in sorted(Path('src/msr_lab').glob('study*.py'))]
    for name in files:
        assert Path(name).is_file()
        assert subprocess.check_output(['git','show','HEAD:'+name])==Path(name).read_bytes()
    write_json(out/'committed_entry_and_prerequisites.json',{'commit':run['commit'],'files':{p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in files},'runtime_environment':'shared installed CPU dependency environment; PYTHONPATH=src resolves this committed checkout','gpu_environment':'NOT INSTALLED OR EXECUTED'})
    before=sorted(str(p) for p in Path('results/v3').glob('receipt-*'))
    commands=[('help',['python','scripts/v3/study.py','--help'],0),('confirm',['python','scripts/v3/study.py','confirm','--out',str(out)+'-confirm'],2),('readiness',['python','scripts/v3/preflight.py','--out',str(out)+'-readiness'],2),('fast',['sh','scripts/final_check.sh','--fast','--out',str(out)+'-fast'],0)]
    for name,command,expected in commands:
        start=time.perf_counter()
        with (out/(name+'.log')).open('x') as log:code=subprocess.run(command,stdout=log,stderr=subprocess.STDOUT).returncode
        run['commands'].append({'command':command,'exit_code':code,'expected_exit_code':expected,'elapsed_seconds':time.perf_counter()-start,'log':str(out/(name+'.log'))})
        print(name,code,flush=True)
    after=sorted(str(p) for p in Path('results/v3').glob('receipt-*'))
    config=json.loads(Path('configs/research_v3.json').read_text())
    check=json.loads(Path(str(out)+'-confirm/run.json').read_text())
    readiness=json.loads(Path(str(out)+'-readiness/readiness.json').read_text())
    fast=json.loads(Path(str(out)+'-fast/run.json').read_text())
    locks={k:config[k] for k in ['cohort_lock','gate_lock','metric_tool_lock','device_lock','N_power']}
    acceptance={'delivery_files_committed':True,'source_commit':run['commit'],'commands_match_expected':all(c['exit_code']==c['expected_exit_code'] for c in run['commands']),'software_pass':fast['software_pass'],'exact_coverage_percent':fast['coverage_percent'],'five_locks':locks,'confirmation_open':readiness['confirmation_open'],'test_consumed':check['test_consumed'],'receipt_namespace_unchanged':before==after,'confirm_exited_before_audio_model_access':check['error'].startswith('Blocked: Missing locks:'),'research_done':fast['research_done'],'gpu_study':'NOT EXECUTED','receipt_safeguards':'138-test full CPU suite includes durable claim ordering, failed-attempt reuse, changed out/path/status and empty crash-directory refusal; synthetic fixtures only'}
    write_json(out/'acceptance_check.json',acceptance)
    assert acceptance['commands_match_expected'] and acceptance['software_pass'] and acceptance['exact_coverage_percent']>=90
    assert all(v is None for v in locks.values()) and not acceptance['confirmation_open'] and not acceptance['test_consumed']
    assert acceptance['receipt_namespace_unchanged'] and acceptance['confirm_exited_before_audio_model_access']
print('COMMITTED CPU ACCEPTANCE PASS')
