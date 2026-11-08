"""Preserve the reviewed aggregate, transform, CV and PQ continuation."""
from common import *


def main():
    ctx=launch('checkpoint-analysis-pipeline',__file__,device='local-audit',parameters=dict(
        real_trials=0,new_B1_scores=0,new_gpu_hours=0,gate_amendment_active=False))
    dest=OUT/'checkpoint-analysis-pipeline';dest.mkdir()
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='research-v5-panel'
    assert not subprocess.check_output(['git','diff','--cached','--name-only'],text=True).strip()
    committed=subprocess.check_output(['git','show','HEAD:'+str(REGISTRY)])
    assert REGISTRY.read_bytes().startswith(committed)
    entries=[json.loads(s) for s in REGISTRY.read_text().splitlines() if s]
    assert len(entries)==len({r['run_id'] for r in entries})
    expected={'b1-aggregate-controls-v2':13,'b1-complete-analysis-controls':21,
              'b1-selection-transform-controls':85,'b1-selection-cv-controls':31}
    for name,count in expected.items():
        r=read(OUT/name/'result.json')
        assert r['status']=='PASS' and r['passed']==count
    assert read(OUT/'pq-baseline-audit-v2/result.json')['failed_pq_checks']==4
    assert read(OUT/'selection-runtime-prepare/result.json')['existing_packages_changed']=={}
    assert read(OUT/'snapshot-ledger-display-verification/result.json')['status']=='PASS'
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],verified_synthetic_counts=expected))
    docs=['B1_AGGREGATE_IMPLEMENTATION.md','B1_SYNTHETIC_MECHANISM.md','WS5_IMPLEMENTATION_STATUS.md',
          'WS5_CV_IMPLEMENTATION.md','PQ_PREPROCESSING_AUDIT.md','B1_STEP0_CHECKS.md',
          'HANDOFF_v16.md','OPERATIONAL_DEVIATIONS.md']
    selected=[str(DOCS/name) for name in docs]
    for name in docs:
        p=dest/'documents'/name;p.parent.mkdir(exist_ok=True);p.write_bytes((DOCS/name).read_bytes())
    for name in ['TA_ADDENDUM_DIRECTION_B.md','TA_ADDENDUM_DIRECTION_B.pdf']:
        assert (DOCS/name).read_bytes()==subprocess.check_output(['git','show','7e97845e:docs/v16/'+name])
    scripts=['b1_aggregate_statistics.py','b1_analysis_contract.py','b1_complete_analysis.py',
        'b1_selection_transform.py','b1_synthetic_mechanism.py','test_b1_aggregate_statistics.py',
        'test_b1_complete_analysis.py','test_b1_selection_transform.py','pq_baseline_audit.py',
        'summarize_pq_audit.py','b1_selection_cv.py','test_b1_selection_cv.py',
        'audit_snapshot_ledger.py','prepare_selection_runtime.py','checkpoint_analysis_pipeline.py']
    selected += ['scripts/v16/'+s for s in scripts]+['tools/overnight_snapshot_v16.py']
    experiments=['b1-aggregate-controls','b1-aggregate-controls-v2','b1-complete-analysis-controls',
        'b1-selection-transform-controls','b1-synthetic-mechanism','b1-selection-cv-controls',
        'pq-baseline-audit','pq-baseline-audit-v2','pq-audit-summary','selection-runtime-prepare',
        'snapshot-ledger-display-fix','snapshot-ledger-display-verification']
    for name in experiments:
        selected += [str(p) for p in (OUT/name).rglob('*') if p.is_file()]
        selected.append(str(OUT/(name+'-launch.json')))
    selected += [str(p) for p in (OUT/'checkpoint-aggregate-transform').rglob('*') if p.is_file()]
    # The original aggregate v2 source changed only after its run; archive was
    # made in that continuation and must still match the launch hash.
    archived=OUT/'checkpoint-aggregate-transform/source-at-launch/b1_aggregate_statistics_v2.py'
    expected_hash=read(OUT/'b1-aggregate-controls-v2/intent.json')
    assert sha(archived)==expected_hash['implementation']['sha256']
    put(dest/'source-archive-pin.json',dict(archive=artifact(archived),
        recorded_intent=artifact(OUT/'b1-aggregate-controls-v2/intent.json')))
    result=dict(utc=now(),status='PASS',registry_append_only=True,synthetic_checks=expected,
        pq_external_parity='FAIL_RETAINED',new_B1_scores=0,real_trials=0,new_gpu_hours=0,
        d1_unchanged=True,gate_amendment_active=False,
        snapshot_ledger_display_corrected=True,previous_failures_retained=True)
    put(dest/'result.json',result)
    record(ctx,'v16_checkpoint_analysis_pipeline',[dest/'intent.json',dest/'result.json',
        dest/'source-archive-pin.json',*list((dest/'documents').glob('*'))],status='PASS')
    selected += [str(p) for p in dest.rglob('*') if p.is_file()]+[str(OUT/'checkpoint-analysis-pipeline-launch.json'),str(REGISTRY)]
    for name in sorted(set(selected)):
        p=Path(name);assert p.is_file() and not p.is_symlink(),name
        raw=p.read_bytes()
        assert ('/'+'Users'+'/').encode() not in raw,'Local path export blocked: '+name
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}',raw),'Credential-like export blocked: '+name
        assert p.stat().st_size<8_000_000,name
        assert p.suffix.lower() not in {'.wav','.flac','.pt','.pth','.safetensors'}
    subprocess.run(['git','add','--',*sorted(set(selected))],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    print(json.dumps(dict(status='PASS',staged_files=len(set(selected)),gates_unchanged=True)))


if __name__=='__main__':main()
