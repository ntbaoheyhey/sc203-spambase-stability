"""Prepare synthetic scale gate/statistics checks; run only on Kaggle."""
from pathlib import Path
import hashlib
import json
import sys
sys.path[:0] = ['scripts/v25', 'scripts/v26']
from prepare_scale_analysis import package, unpack, verified


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    old = unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    files = {n: old['files'][n] for n in ['offline_bootstrap_worker.py', 'kaggle_runtime.py', 'wheels-expected.json']}
    fad = unpack(Path('outputs/v25/jobs/a-analysis-joint-reference16-r1/run.py'))
    fp, fm, fr = verified('v26-heldout-stat-tests-r1', 'heldout-stat-tests/result.json')
    assert fr['all_pass'] and fr['tests'] == 20
    files['pinned_fad.py'] = fad['files']['pinned_fad.py']
    assert hashlib.sha256(files['pinned_fad.py'].encode()).hexdigest() == fm['source_hashes']['pinned_fad.py']
    sources = {n: 'scripts/v26/'+n for n in ['stitch_aggregate.py', 'stitch_contract.py', 'pilot_contract.py',
        'k4_contract.py', 'heldout_scale_contract.py', 'heldout_plan.py']}
    sources.update({n: 'scripts/v28/'+n for n in ['k7_scale_contract.py', 'k7_scale_plan.py',
        'k7_scale_scalar_worker.py', 'k7_scale_fad_worker.py', 'k7_scale_finish_worker.py', 'k7_scale_test_worker.py']})
    sources['test_k7_scale_contract.py'] = 'tests/v28/test_k7_scale_contract.py'
    files.update({n: Path(p).read_text() for n, p in sources.items()})
    assert hashlib.sha256(files['heldout_scale_contract.py'].encode()).hexdigest() == fm['source_hashes']['heldout_scale_contract.py']
    inputs = [fp, Path('docs/v26/prereg/K7_SCALE_ANALYSIS.md'), *map(Path, sources.values())]
    result = package('v26-k7-scale-stat-tests-r1', 'sirvesta128', files, {}, inputs, 'k7-scale-tests')
    folder = Path('outputs/v25/jobs')/result['job']; folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(result['code'])
    for n, key in [('manifest.json', 'manifest'), ('kernel-metadata.json', 'metadata')]:
        (folder/n).write_text(json.dumps(result[key], indent=2)+'\n')
    print(json.dumps(dict(job=result['job'], tests=13, submitted=False, local_numerical_execution=False)))


if __name__ == '__main__': main()
