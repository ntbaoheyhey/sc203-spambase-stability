"""Metadata admission for a preregistered TRAIN-only v30 study."""
import hashlib
import json
from pathlib import Path
import subprocess


def allowed(manifest):
    if manifest.get('study') != 'H1' or manifest.get('new_test_compute') is not False:
        return False
    if manifest.get('v30_authority') != 'docs/v30/prereg/H1.md':
        return False
    if manifest.get('phase') not in ['inference', 'scoring', 'aggregate', 'bundle']:
        return False
    prereg = Path('docs/v30/prereg/H1.md')
    cohort = Path('outputs/v26/cohorts/k1plus_train64.json')
    request = Path('docs/v30/REQUEST_v30.md')
    for path in [prereg, cohort, request]:
        if not path.is_file(): return False
        result = subprocess.run(['git', 'show', 'HEAD:' + str(path)], capture_output=True)
        if result.returncode or result.stdout != path.read_bytes(): return False
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    ids = json.loads(cohort.read_text())['source_ids']; actual = manifest.get('source_ids', [])
    return (manifest.get('prereg_sha256') == digest(prereg)
        and manifest.get('cohort_sha256') == digest(cohort)
        and len(ids) == len(set(ids)) == 64 and bool(actual)
        and len(actual) == len(set(actual)) and set(actual).issubset(ids)
        and manifest.get('account') == 'aajayagh')
