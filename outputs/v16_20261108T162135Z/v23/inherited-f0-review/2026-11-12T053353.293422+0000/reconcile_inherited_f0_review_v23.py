"""Reconcile inherited F0 control flow and document the original off-array limit."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/inherited-f0-review' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/inherited F0 closure review: authority=D-0/W.1/W.6/5b; duplicate check=original scorer submission/collection identities, paired-identity receipt and active closure controller; account=none/GPU=0. Metadata and source-code inspection only; preserve running jobs, original arrays/seals and amendments.')
pins = {}
for rel in ['v22/phase-r-combined-v1/analysis.json', 'v22/phase-r-combined-v1/audit.json',
            'v20b/f0-sampler-v23/collected-summary/f0-sampler-replay/result.json',
            'v20b/f0-real-mount-v23/collected-summary/prepared-mount-verification/result.json',
            'v23/f0-paired-identity-v1/receipt.json',
            'v23/f0-gate-owner-local-plan-v2/receipt.json']:
    path = base / rel
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    pins[str(path)] = sha(path)
paired = read(base / 'v23/f0-paired-identity-v1/receipt.json')
assert paired['status'] == 'PASS_ORIGINAL_F0_PAIRED_IDENTITIES'
rows, counts = [], {}
for arm, first in [('FGD', 'fgd-f0-score-01-temp-v23'), ('DFT', 'dft-f0-score-01-r1-v23')]:
    counts[arm] = dict(submitted=0, collected=0)
    for index in range(1, 20):
        folder = base / 'v20b' / (first if index == 1 else arm.lower() + '-f0-score-' + format(index, '02d') + '-v23')
        identity = folder / 'submission.json'
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(identity)]) == identity.read_bytes()
        collection = folder / 'summary-collection.json'
        saved_status = folder / 'latest-status.json'
        counts[arm]['submitted'] += 1
        counts[arm]['collected'] += int(collection.exists())
        rows.append(dict(arm=arm, folder=str(folder), submission_sha256=sha(identity),
                         collection_sha256=sha(collection) if collection.exists() else None,
                         saved_status=read(saved_status)))
sources = ['src/sonic_panel/fgd_f0_evaluation.py', 'src/sonic_panel/fgd_f0_render.py',
           'src/sonic_panel/dft_f0.py', 'src/sonic_panel/dft_f0_execution.py']
for name in sources:
    path = Path(name)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + name]) == path.read_bytes()
    pins[name] = sha(path)
commands = subprocess.check_output(['ps', '-axo', 'pid,etime,command'], text=True)
controllers = [line.strip().replace(str(Path.home()), '<HOME>') for line in commands.splitlines()
               if 'watch_f0_to_gate_ready_current_v23.py' in line and ' -lc ' not in line]
assert controllers, 'Inspect original controller before launching any collector'
record = dict(utc=utc(), status='RECONCILED_INHERITED_F0_CLOSURE', documents=documents,
              pins=pins, counts=counts, original_scorers=rows, controllers=controllers,
              off_reference_array_saved=False,
              off_reference_limit='Original render functions persist only the off/base reference hash and within-render equality; full off/base arrays are not among exported arms. Cross-job numerical differences cannot be recovered from those hashes.',
              original_pairing_samples=paired['samples'],
              cross_job_off_hash_differences=len(paired['cross_job_off_reference_differences']),
              local_metric_calls=0, local_statistical_calls=0, model_calls=0, new_jobs=0,
              gpu_hours=0, free_bytes=shutil.disk_usage('.').free)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
(dest / 'commits-since-prompt.txt').write_text(subprocess.check_output(['git', 'log', '--oneline', '1146b981..HEAD'], text=True))
shutil.copyfile(__file__, dest / Path(__file__).name)
report = Path('docs/v23/F0_RESULTS.md')
text = '\nThe original renderer exports the active arms and clean reference, but retains the off/base waveform only as a hash and within-render equality flag. Therefore the numerical magnitude of the 56 cross-job differences cannot be recovered from saved hashes. Quantifying a new execution would not reconstruct the original difference. Source review and hashes: `' + str(dest / 'receipt.json') + '`.\n'
assert 'numerical magnitude of the 56 cross-job differences cannot be recovered' not in report.read_text()
with report.open('a') as stream:
    stream.write(text)
reconcile = Path('docs/v23/RECONCILE_v23.md')
with reconcile.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — inherited scorer closure and hash limitation\n\n'
                 '| Item | State | Evidence / continuation |\n|---|---|---|\n'
                 '| Phase R, W.1 sampler/bounds, W.2 private cache, W.3 preparation/research | DONE | Original evidence retained and key hashes reverified. |\n'
                 '| F0 CPU training, 38 renders and 38 scorer submissions | DONE | Original step-77 checkpoint pair and 448 shared latent/reference identities retained. |\n'
                 '| Full F0 score collection / independent gates | IN PROGRESS | Original closure controller retained; collected FGD ' + str(counts['FGD']['collected']) + '/19, DFT ' + str(counts['DFT']['collected']) + '/19. |\n'
                 '| Cross-job off/base numerical magnitude | NOT MEASURED | Original arrays were not persisted; hashes alone cannot quantify differences. Within-job w=0 rule is unchanged. |\n'
                 '| Blend frontier | IN PROGRESS | Preserve original serial owner and predecessor seals. |\n'
                 '| F1/G-F1, V.6 switch, F2 freeze | NOT STARTED | Independent F0 gates pending. |\n\n'
                 'No amendment, scientific request or completed preparation was repeated. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/inherited F0 review: original closure controller preserved; no off-array magnitude can be inferred from stored hashes; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile inherited F0 closure and off-array limitation',
           'Preserve the existing closure controller; when one arm has all 19 collected original partitions, bind its unique gate with prepare_final_gate_owner_local_v23.py, verify private mounts, and submit once on sirvesta128. Continue original blend owner; F1/F2 remain gated.',
           [dest, report, reconcile])
print(json.dumps(dict(status=record['status'], counts=counts, receipt=str(dest / 'receipt.json'))), flush=True)
