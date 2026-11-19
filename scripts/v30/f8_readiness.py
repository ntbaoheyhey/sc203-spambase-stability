"""Read-only F8 package audit. This script cannot launch an evaluation."""
import hashlib
import json
from pathlib import Path


def main():
    path=Path('outputs/v30/f8/candidate_plan.json'); plan=json.loads(path.read_text())
    assert plan['official_test_execution_authorized'] is False
    for pin in plan['pins']:
        assert hashlib.sha256(Path(pin['path']).read_bytes()).hexdigest()==pin['sha256'],pin['path']
    freeze=Path('docs/v25/FREEZE.md')
    print(json.dumps(dict(status='DRAFT_G3_FREEZE_F8_PENDING',
        candidate_snapshot_verified=True,final_freeze_present=freeze.is_file(),
        official_test_execution_authorized=False,job_packages_created=0,
        missing=plan['missing_before_final_freeze'],
        next_action='Complete TRAIN evidence and final freeze before team F8 decision'),indent=2))


if __name__=='__main__':main()
