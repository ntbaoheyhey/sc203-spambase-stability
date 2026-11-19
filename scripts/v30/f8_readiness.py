"""Read-only F8 package audit. This script cannot launch an evaluation."""
import hashlib
import json
from pathlib import Path


def main():
    path=Path('outputs/v30/f8/candidate_plan.json'); plan=json.loads(path.read_text())
    assert plan['official_test_execution_authorized'] is False
    for pin in plan['pins']:
        assert hashlib.sha256(Path(pin['path']).read_bytes()).hexdigest()==pin['sha256'],pin['path']
    missing = list(plan['missing_before_final_freeze'])
    evidence = {}
    for label, job, status, count in [
        ('H1 full quality verdict', 'v30-h1-aggregate-r1', 'COMPLETE_H1_AGGREGATE', 64),
        ('H3 measured generality', 'v30-h3-summary-r1', 'COMPLETE_H3_SUMMARY', 16),
    ]:
        proof_path = Path('outputs/v30/provenance') / (job + '_verified.json')
        if not proof_path.is_file():
            continue
        proof = json.loads(proof_path.read_text())
        result_path = Path(proof['result_path'])
        assert proof['job'] == job
        assert hashlib.sha256(result_path.read_bytes()).hexdigest() == proof['result_sha256']
        result = json.loads(result_path.read_text())
        assert result['status'] == status and result['n_sources'] == count
        assert result['official_split'] == 'train'
        assert result.get('test_accessed', result.get('fresh_test_accessed')) is False
        if job == 'v30-h1-aggregate-r1':
            verdict = result['upstream_fix']['verdict']
            complete = verdict in ['WIN', 'NULL']
        else:
            verdict = result['verdict']
            complete = verdict in ['REPLICATED_PAIRED_BENEFIT', 'POLICY_CLASS_OBSERVED_QUALITY_MIXED']
        evidence[label] = dict(proof_path=str(proof_path), result_sha256=proof['result_sha256'],
            verdict=verdict, complete=complete)
        if complete and label in missing:
            missing.remove(label)
    freeze=Path('docs/v25/FREEZE.md')
    print(json.dumps(dict(status='DRAFT_G3_FREEZE_F8_PENDING',
        candidate_snapshot_verified=True,final_freeze_present=freeze.is_file(),
        official_test_execution_authorized=False,job_packages_created=0,
        snapshot_missing_before_final_freeze=plan['missing_before_final_freeze'],
        current_train_evidence=evidence,
        missing=missing,
        next_action='Complete TRAIN evidence and final freeze before team F8 decision'),indent=2))


if __name__=='__main__':main()
