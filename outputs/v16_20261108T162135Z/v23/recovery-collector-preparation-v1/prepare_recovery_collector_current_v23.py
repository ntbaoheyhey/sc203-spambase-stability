"""Prepare metadata collection for distinct recoveries, preserving request owners."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base/'v23/recovery-collector-preparation-v1'
assert not dest.exists()
progress('PRE-STEP v23/recovery report collection preparation: authority=W.6/5b and pre-metric recovery scope; duplicate check=original collector retained, no recovery submitted, frozen request ownership unchanged; account=none/GPU=0. Add original-owner verification for distinct recovery reports and record the collected nine-test certificate. No local tests, scoring, analysis or audio processing.')
source = Path('.qa/v21/scripts/collect_pareto_results_v23.py')
target = source.with_name('collect_pareto_recovery_results_v23.py')
assert not target.exists()
text = source.read_text()
old = "            bound, = [j for j in binding['jobs'] if j['folder'] == str(folder)]"
new = """            bound_folder = str(folder)
            if 'mount_scope' in inputs:
                scope = inputs['mount_scope']
                parent = Path(scope['original_job'])
                assert parent.parent == base / 'v20b' and parent.name.startswith('blend-score-')
                assert scope['recovery_number'] == 1
                assert folder.name == parent.name.removesuffix('-v23') + '-r1-v23'
                assert scope['original_input']['path'] == str(parent / 'inputs.json')
                assert sha(parent / 'inputs.json') == scope['original_input']['sha256']
                assert subprocess.check_output(['git', 'show', 'HEAD:' + str(parent / 'inputs.json')]) == (parent / 'inputs.json').read_bytes()
                original = read(parent / 'inputs.json')
                assert {k:v for k,v in inputs.items() if k != 'mount_scope'} == original
                assert read(parent / 'summary-collection.json')['status'] == 'ERROR'
                failure = read(parent / 'collected-summary/pareto-launch-failure.json')
                assert (failure['stage'], failure['error_type']) in {('certified-scoring', 'ValueError'), ('offline-bootstrap', 'PermissionError')}
                proof = scope['certificate']
                assert sha(proof['path']) == proof['sha256']
                assert read(proof['path'])['status'] == 'PASS_ORIGINAL_MOUNT_SCOPE'
                bound_folder = str(parent)
                record['original_request_owner_folder'] = bound_folder
            bound, = [j for j in binding['jobs'] if j['folder'] == bound_folder]"""
assert text.count(old) == 1
target.write_text(text.replace(old, new))
dest.mkdir(parents=True)
shutil.copyfile(source, dest/'original-collector.py')
shutil.copyfile(target, dest/target.name)
shutil.copyfile(__file__, dest/Path(__file__).name)
certificate = base/'v20b/blend-plan-report-check-v2-v23/collected-summary/pareto-report-contracts/result.json'
assert subprocess.check_output(['git','show','HEAD:'+str(certificate)]) == certificate.read_bytes()
value = read(certificate)
assert value['status'] == 'PASS_PARETO_REPORT_CONTRACTS' and value['tests'] == 9
assert value['failures'] == value['errors'] == 0
record = dict(utc=utc(), status='PREPARED_ORIGINAL_OWNER_RECOVERY_COLLECTION', documents=documents,
              original_collector_sha256=sha(source), recovery_collector_sha256=sha(target),
              report_certificate=dict(path=str(certificate), sha256=sha(certificate)),
              metric_calls=0, statistical_calls=0, local_tests=0, remote_jobs=0, gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
doc = Path('docs/v23/BLEND_EXECUTION_PARALLEL.md')
with doc.open('a') as stream:
    stream.write('\n## '+record['utc']+' — report contracts certified; recovery collection prepared\n\n'
        'The original Kaggle report certificate passes 9/9 tests with no failures or errors. '
        'Distinct pre-metric scorer recoveries retain their original frozen request owner, complete key inventory and numerical inputs. '
        'The metadata collector now checks that mapping explicitly; it cannot assign new requests or repeat scores. '
        'The original collector and source bytes are archived. Recovery submission still waits for the original mount/hash probe. '
        'Evidence: `'+str(dest/'receipt.json')+'`.\n')
doc_f0 = Path('docs/v23/F0_RESULTS.md')
old_remaining = 'Collect each original score partition once, audit its seals on Kaggle, and run each unchanged full-support gate once on sirvesta128 after incoming private-input verification.'
new_remaining = 'All 38 original score partitions have been collected. The two unchanged full-support gate jobs are already submitted on sirvesta128; collect their original terminal reports after their Kaggle seal audits. Their identities and current timestamped status are in STATE.md.'
contents = doc_f0.read_text()
assert contents.count(old_remaining) == 1
doc_f0.write_text(contents.replace(old_remaining, new_remaining))
progress('RESULT v23/recovery collection prepared and report certificate recorded; evidence='+str(dest/'receipt.json'))
checkpoint('v23 verify Pareto report contracts and recovery collection',
    'Collect original mount probe and gate reports; verify the mount certificate before one unique scoped recovery. Hold unused faulty global-search templates. Preserve frozen request ownership and all scientific gates.',
    [dest, doc, doc_f0])
print(json.dumps(dict(status=record['status'], receipt=str(dest/'receipt.json'))), flush=True)
