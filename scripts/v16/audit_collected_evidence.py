"""Audit receipt/table linkage and report exports using already-scored fixtures."""
import copy
import csv
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import traceback

from common import OUT, artifact, launch, now, put, read, record, redact, stop
from b1_collected_evidence import EvidenceReader, verify_collection, digest


def main():
    ctx=launch('collected-evidence-audit-repair2',__file__,parameters=dict(scope='generated_fixture_only',
        new_model_calls=0,new_metric_calls=0,official_audio_reads=0,new_gpu_hours=0))
    dest=OUT/'collected-evidence-audit-repair2'
    dest.mkdir()
    previous=OUT/'collected-evidence-audit-repair1'
    (dest/'rules_before.py').write_bytes((previous/'rules_before.py').read_bytes())
    roots=(OUT/'local-only/campaign-batching-audit/campaign',
           OUT/'local-only/b1-streaming-score-order-recovery/scores',
           OUT/'local-only/b1-streaming-score-controls/renders')
    pins=[artifact('scripts/v16/'+n+'.py') for n in ('b1_collected_evidence','b1_official_analysis',
        'b1_report_export','b1_decision_rules','audit_collected_evidence')]
    put(dest/'intent.json',dict(utc=now(),sources=pins,parameters=ctx['parameters'],
        fixture=artifact(roots[0]/'tables.json'),prior_rules=artifact(dest/'rules_before.py'),
        retained_failure=artifact(previous/'result.json'),correction='Use established device environment with existing Matplotlib; no package changes'))
    checks=[];result={}
    def check(name,value):
        checks.append(dict(name=name,passed=bool(value)))
        if not value:raise AssertionError(name)
    def reject(name,fn):
        try:fn()
        except (ValueError,RuntimeError):check(name,True)
        else:check(name,False)
    try:
        reader=EvidenceReader()
        tables,evidence=verify_collection(*roots,scope='synthetic',reader=reader)
        check('two_generated_samples_link_to_completed_evaluations',tables['samples']==2 and evidence['samples']==2)
        check('scores_and_embeddings_unchanged',tables==read(roots[0]/'tables.json'))
        check('all_fixture_identities_retained',all(r['sample_id'].startswith('synthetic-') for r in tables['manifest']))
        put(dest/'fixture-evidence.json',evidence)
        def mutate(path,transform):
            probe=EvidenceReader();probe.pins=copy.deepcopy(reader.pins)
            probe.documents=copy.deepcopy(reader.documents)
            transform(probe.documents[str(path)])
            return lambda:verify_collection(*roots,scope='synthetic',reader=probe)
        table_path=roots[0]/'tables.json'
        reject('altered_table_value_refused',mutate(table_path,lambda t:t['scores'][0].update(value=12345.0)))
        reject('missing_flattened_score_refused',mutate(table_path,lambda t:t['scores'].pop()))
        reject('altered_flattened_embedding_refused',mutate(table_path,lambda t:t['embeddings'][0]['embedding'].__setitem__(0,12345.0)))
        reject('wrong_source_count_refused',mutate(table_path,lambda t:t.update(sources=200)))
        reject('mixed_scope_refused',mutate(table_path,lambda t:t.update(scope='official_test')))
        sample=roots[1]/'samples'/(digest(tables['manifest'][0]['sample_id'])+'.json')
        reject('sample_score_not_matching_leaf_refused',mutate(sample,lambda t:t['scores'][0].update(value=12345.0)))
        reject('sample_source_mismatch_refused',mutate(sample,lambda t:t.update(source_id='synthetic-wrong')))
        reject('duplicate_branch_lineage_refused',mutate(sample,lambda t:t['receipts'].__setitem__(0,t['receipts'][1])))
        receipt=Path(tables['receipts'][0]['scalar']['path'])
        reject('changed_leaf_request_refused',mutate(receipt,lambda t:t['request'].update(kind='embedding')))
        reject('changed_completion_seal_refused',mutate(receipt.with_name('complete.json'),lambda t:t.update(result_sha256='0'*64)))
        render=roots[2]/'samples'/(digest(tables['manifest'][0]['sample_id'])+'.json')
        reject('changed_render_formula_refused',mutate(render,lambda t:t['branches']['B1-0']['specification'].update(branch='B1-C')))
        reject('official_collection_rejected_before_directory_read',lambda:verify_collection(
            Path('must-not-exist-a'),Path('must-not-exist-b'),Path('must-not-exist-c'),scope='official_test'))
        command=[sys.executable,'scripts/v16/b1_official_analysis.py']
        run=subprocess.run(command,capture_output=True,text=True)
        failure=json.loads(run.stdout)
        check('official_analysis_refused_at_real_gates',run.returncode==3 and 'B1_OFFICIAL_GATE_CLOSED' in failure['error'])
        check('all_three_failed_gates_reported',all(x in failure['error'] for x in ('Step0','external_scalar_parity','external_PQ_parity')))
        check('no_official_analysis_directory_created',not (OUT/'b1-official-analysis').exists())
        put(dest/'official-refusal.json',failure)
        # Reuse a completed analysis rather than recompute any FAD/model scores.
        from b1_decision_rules import evaluate_rules
        from b1_report_export import export_report
        spec=importlib.util.spec_from_file_location('original_fixture_rules',dest/'rules_before.py')
        old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
        report=read(OUT/'b1-fixed-file-controls-repair1/analysis.json')
        decisions=evaluate_rules(report,scope='synthetic')
        check('all_original_fixture_rule_outcomes_unchanged',decisions==old.evaluate_rules(report,scope='synthetic'))
        data=read(OUT/'b1-fixed-file-controls-repair1/tables.json')
        exports=export_report(dest/'report',report,decisions,data)
        check('export_preserves_5750_means',sum(1 for _ in csv.DictReader((dest/'report/all_means.csv').open()))==5750)
        check('export_preserves_4600_holm_slots',sum(1 for _ in csv.DictReader((dest/'report/all_contrasts.csv').open()))==4600)
        check('all_322_criterion_cells_exported',sum(1 for _ in csv.DictReader((dest/'report/seven_criteria.csv').open()))==322)
        check('all_92_fidelity_components_present',sum(1 for _ in csv.DictReader((dest/'report/fidelity_budget.csv').open()))==92)
        check('all_23_groups_in_markdown',sum(line.startswith('## ') and line!='## Fidelity budget' for line in
            (dest/'report/REPORT.md').read_text().splitlines())==23)
        check('fixture_scientific_verdict_remains_absent',decisions['scientific_verdict'] is None and not decisions['method_selected'])
        reject('official_rule_claim_refused',lambda:evaluate_rules(report,scope='official_test'))
        bad=copy.deepcopy(report);bad['means'][0]['mean']=999.0
        reject('mismatched_analysis_mean_refused',lambda:export_report(dest/'must-not-exist',bad,
            evaluate_rules(bad,scope='synthetic'),data))
        check('rejected_report_created_no_directory',not (dest/'must-not-exist').exists())
        check('audited_source_hashes_unchanged',all(artifact(p['path'])==p for p in pins))
        result=dict(status='PASS_EVIDENCE_AND_EXPORT_PENDING_VISUAL_QA',exports=exports,
            model_calls=0,metric_calls=0,official_audio_reads=0,official_scores=0,new_gpu_hours=0,
            scientific_verdict=None,limitation='Existing generated fixtures only; official successful path remains unverified.')
    except BaseException as exc:
        result=dict(status='FAIL',error=redact(str(exc)),traceback=redact(traceback.format_exc()),
            scientific_verdict=None,new_gpu_hours=0)
    finally:
        result.update(utc=now(),checks=checks,passed=sum(c['passed'] for c in checks),total=len(checks))
        put(dest/'result.json',result)
        record(ctx,'v16_collected_evidence_audit_repair2',[p for p in dest.iterdir() if p.is_file()],
            status=result['status'],split='generated_fixture_only')
    print(json.dumps({k:v for k,v in result.items() if k not in ('checks','exports','traceback')}))
    if result['status']=='FAIL':raise RuntimeError('Evidence audit failed; receipts retained')


if __name__=='__main__':main()
