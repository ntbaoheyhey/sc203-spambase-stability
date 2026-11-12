"""Reconcile original Kaggle certificates and joint ownership; metadata only."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/joint-freeze-closure-v1'
assert not dest.exists()
progress('PRE-STEP v23/D-0 joint freeze closure: authority=D-0/V change 2/W.6/5b; duplicate check=original collected planner and contract identities, no scientific blend/PQ launch; account=none/GPU=0. Verify committed metadata and source hashes only; no metrics, tests, audio or statistics on Mac.')
pins = {}

def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    pins[str(path)] = sha(path)
    return read(path)

folder = base / 'v20b/blend-plan-joint-r2-v23'
collection = pin(folder / 'summary-collection.json')
assert collection['status'] == 'COMPLETE'
root = folder / 'collected-summary/joint-request-plan'
summary = pin(root / 'result.json')
assert summary['status'] == 'COMPLETE_JOINT_REQUEST_PLAN'
members = {item['path']: item['sha256'] for item in collection['files']}
for name, digest in summary['outputs'].items():
    path = root / name
    assert members[str(path)] == sha(path) == digest
    pin(path)
freeze = read(root / 'freeze.json')
assert freeze['status'] == 'FROZEN_DISJOINT_BLEND_REQUESTS'
assert freeze['pending_original_f0_collisions'] == []
assert summary['blend_sources'] == 58 and summary['f0_sources_per_arm'] == 64
assert summary['metric_calls'] == summary['model_calls'] == summary['statistical_calls'] == 0
certificates = []
for job, leaf, status, count in [
    ('blend-score-contract-v23', 'blend-score-contracts', 'PASS_DISJOINT_BLEND_SCORING_CONTRACTS', 14),
    ('blend-score-f0-pq-contract-v23', 'f0-pq-contracts', 'PASS_F0_PQ_OWNERSHIP_CONTRACTS', 7),
    ('blend-score-pq-launch-check-v23', 'f0-pq-launch-contracts', 'PASS_F0_PQ_LAUNCH_CONTRACTS', 5),
]:
    path = base / 'v20b' / job / 'collected-summary' / leaf / 'result.json'
    value = pin(path)
    assert value['status'] == status and value['tests'] == count
    assert value['failures'] == value['errors'] == value['metric_calls'] == value['model_calls'] == 0
    for target, digest in value['source_hashes'].items():
        current = Path('src') / target if target.startswith('sonic_panel/') else Path('tests/v23') / target
        assert sha(current) == digest, current
    certificates.append(dict(path=str(path), sha256=sha(path), tests=count))
for name in ['v22/phase-r-combined-v1/analysis.json', 'v22/phase-r-combined-v1/audit.json',
             'v20b/f0-sampler-v23/collected-summary/f0-sampler-replay/result.json',
             'v20b/f0-real-mount-v23/collected-summary/prepared-mount-verification/result.json',
             'v23/f0-paired-identity-v1/receipt.json']:
    pin(base / name)
gate_states = {}
for arm in ('dft', 'fgd'):
    gate = base / 'v20b' / (arm + '-f0-gate-v23')
    pin(gate / 'submission.json')
    gate_states[arm] = read(gate / 'latest-status.json')
assert all(not p.name.startswith(('blend-score-owner-', 'blend-score-pq-owner-'))
           for p in (base / 'v20b').glob('*/submission.json'))
dest.mkdir(parents=True)
record = dict(utc=utc(), status='VERIFIED_COMMITTED_JOINT_FREEZE_AND_EXECUTION_CERTIFICATES',
              documents=documents, pins=pins, certificates=certificates, summary=summary,
              gate_states=gate_states, free_bytes=shutil.disk_usage('.').free,
              scientific_calls=0, local_tests=0, submissions=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/RECONCILE_v23.md')
with doc.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — original joint ownership and certificates closed\n\n'
        '| Item | State | Evidence / continuation |\n|---|---|---|\n'
        '| Phase R final / W.1 replay / W.2 private cache | DONE | Committed result hashes verified in closure receipt. |\n'
        '| W.3 research, encoder-X contracts and profile | DONE | Existing RESEARCH_v23 and original profile retained. F1 integration remains gated. |\n'
        '| Matched F0 training, 38 renders and score collections | DONE | Original 77-step CPU pair; paired identity receipt reverified. |\n'
        '| Independent F0 full-support gates | IN PROGRESS | Original gate identities and latest read-only observations retained. |\n'
        '| Six serial blend owners and 17 reserved renders | DONE | Original immutable planner binds their completed receipts. |\n'
        '| Joint request ownership freeze | DONE | Original Kaggle plan: ' + str(summary['new_blend_requests']) + ' new blend and ' + str(summary['new_f0_pq_requests']) + ' supplemental PQ requests, zero pending collisions. |\n'
        '| Unique blend / PQ ownership / PQ launcher contracts | DONE | Original Kaggle certificates: 14 / 7 / 5 tests, zero failures. |\n'
        '| Remaining blend and F0 PQ scoring | NOT STARTED | Bind unique original owners to the committed freeze and verify private inputs. |\n'
        '| Pareto report / G-F1 / two-seed robustness / F2 | NOT STARTED | Full-support evidence and unchanged branch gates remain required. |\n'
        '| W.4-W.6 operations and GPU ledger | IN PROGRESS | Kaggle-only compute; current disk and existing receipts retained. |\n\n'
        'Evidence: `' + str(dest / 'receipt.json') + '`. No amendment, scientific request or original job repeated.\n')
parallel = Path('docs/v23/BLEND_EXECUTION_PARALLEL.md')
with parallel.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — original joint freeze and launcher certificate verified\n\n'
        'The original Kaggle planner and all collected plan hashes match the committed freeze. It excludes 15,393 existing requests, assigns 10,962 new blend requests and 896 new F0 PQ requests, and records no pending collision. The original 14/7/5-test certificates pass and match current sources. No metric was called in this closure. Bind and submit each unique owner once after session feasibility and private access checks. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/joint freeze closure: committed original ownership and certificates verified; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 close original joint request freeze and PQ certificate',
    'Bind unique remaining blend and supplemental PQ scorers to the committed joint freeze; verify private mounted inputs and session bounds. Preserve both running original F0 gates; F1/F2 remain gated.',
    [dest, doc, parallel])
print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'))), flush=True)
