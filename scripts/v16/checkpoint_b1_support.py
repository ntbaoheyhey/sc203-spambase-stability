"""Archive and stage reviewed B1 support work; no real-data gate changes."""
from common import *


def main():
    ctx=launch('checkpoint-b1-support',__file__,device='local-audit',parameters=dict(
        real_B1_scored=False,selection_started=False,new_gpu_hours=0,gate_amendment_active=False))
    dest=OUT/'checkpoint-b1-support';dest.mkdir()
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='research-v5-panel'
    assert not subprocess.check_output(['git','diff','--cached','--name-only'],text=True).strip()
    prior=subprocess.check_output(['git','show','HEAD:'+str(REGISTRY)])
    assert REGISTRY.read_bytes().startswith(prior)
    rows=[json.loads(line) for line in REGISTRY.read_text().splitlines()]
    assert len(rows)==len({r['run_id'] for r in rows})
    checks={}
    for name in ['target-guard-contract','selection-folds-prospective','kl-precision-audit',
                 'b1-analysis-contract-controls','v15-completion-ingestion']:
        p=OUT/name/'result.json';r=read(p)
        assert r['status'] in ['PASS','PASS_METADATA_ONLY','DIAGNOSTIC_COMPLETE','PASS_RECEIPTS_DESCRIPTIVE_ONLY']
        checks[name]=artifact(p)
    put(dest/'intent.json',dict(utc=now(),results=checks,parameters=ctx['parameters']))
    docs=['KL_NUMERICAL_PRECISION.md','TARGET_GUARD_IMPLEMENTATION.md','WS5_PROSPECTIVE_SELECTION.md',
          'B1_ANALYSIS_CONTRACT.md','V15_RECEIPT_INGESTION.md','HANDOFF_v16.md']
    for name in docs:
        snap=dest/'documents'/name;snap.parent.mkdir(exist_ok=True)
        snap.write_bytes((DOCS/name).read_bytes())
    assert (DOCS/'TA_ADDENDUM_DIRECTION_B.md').read_bytes()==subprocess.check_output(['git','show','7e97845e:docs/v16/TA_ADDENDUM_DIRECTION_B.md'])
    assert (DOCS/'TA_ADDENDUM_DIRECTION_B.pdf').read_bytes()==subprocess.check_output(['git','show','7e97845e:docs/v16/TA_ADDENDUM_DIRECTION_B.pdf'])
    selected=[str(DOCS/name) for name in docs]+[
        'docs/v15/'+name for name in ['P1_FULL_REPORT.md','HANDOFF_v15.md','BACKLOG_STATUS.md','CURRENT_ARTIFACTS.md']]
    selected += ['scripts/v16/'+name for name in ['audit_target_guard.py','target_guard.py','prepare_selection_folds.py',
        'kl_precision_audit.py','b1_analysis_contract.py','test_b1_analysis_contract.py',
        'ingest_v15_completion.py','checkpoint_b1_support.py']]
    for name in checks:
        selected += [str(p) for p in (OUT/name).rglob('*') if p.is_file()]
        launch_name={'target-guard-contract':'target-guard-contract','selection-folds-prospective':'selection-folds-prospective',
            'kl-precision-audit':'kl-precision-audit','b1-analysis-contract-controls':'b1-analysis-contract-controls',
            'v15-completion-ingestion':'v15-completion-ingestion'}[name]
        selected.append(str(OUT/(launch_name+'-launch.json')))
    result=dict(utc=now(),status='PASS',results=checks,registry_append_only=True,
        published_d1_unchanged=True,original_gates_unchanged=True,new_gpu_hours=0,
        scopes=['cached_baseline_numerical_diagnostic','synthetic_software_controls',
                'official_val_metadata_only','official_test_historical_descriptive_receipts'])
    put(dest/'result.json',result)
    record(ctx,'v16_checkpoint_b1_support',[dest/'intent.json',dest/'result.json',
        *list((dest/'documents').glob('*'))],status='PASS')
    selected += [str(p) for p in dest.rglob('*') if p.is_file()]+[str(OUT/'checkpoint-b1-support-launch.json'),str(REGISTRY)]
    for name in sorted(set(selected)):
        p=Path(name);assert p.is_file() and not p.is_symlink()
        raw=p.read_bytes()
        assert ('/'+'Users'+'/').encode() not in raw, 'Local path export blocked: '+name
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}',raw),'Credential-like export blocked'
        assert p.stat().st_size<8_000_000
    subprocess.run(['git','add','--',*sorted(set(selected))],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    print(json.dumps(dict(status='PASS',staged_files=len(set(selected)),d1_unchanged=True,gate_amendment_active=False)))


if __name__=='__main__':main()
