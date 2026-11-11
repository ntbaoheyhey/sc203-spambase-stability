"""Close original W.2 certificate and record the completed CPU DFT metadata."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
progress('PRE-STEP v23/D-0 W2 and original DFT closure: authority=D-0, W.1/W.2/W.6 and 5b/5e; duplicate check=original COMPLETE mount certificate and original DFT final metadata, no evaluation submission; account=none/quota=0 GPU. Check JSON receipts only; no audio, checkpoint transfer, model, metric or statistical recomputation.')
dest = base / 'v23/mount-and-dft-reconciliation' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
paths = [base / 'v20b/f0-real-mount-v23/summary-collection.json',
         base / 'v20b/dft-f0-cpu-r1-v22/summary-collection.json',
         base / 'v20b/f0-sampler-v23/collected-summary/f0-sampler-replay/result.json',
         base / 'v20b/f0-dev-io-v23/collected-summary/f0-dev-io-profile/result.json',
         base / 'v22/phase-r-combined-v1/analysis.json',
         base / 'v22/phase-r-combined-v1/audit.json']
for collection in paths[:2]:
    for pin in read(collection)['files']:
        assert sha(pin['path']) == pin['sha256']
        paths.append(Path(pin['path']))
for path in paths:
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
mount_path = base / 'v20b/f0-real-mount-v23/collected-summary/prepared-mount-verification/result.json'
training_path = base / 'v20b/dft-f0-cpu-r1-v22/collected-summary/dft-f0/result.json'
mount, training = read(mount_path), read(training_path)
assert mount['status'] == 'PASS_REAL_PRIVATE_PREPARED_F0_MOUNT'
assert training['status'] == 'TRAINED_PENDING_F0_DEV_GATE' and training['fixed_steps_complete']
receipt = dict(utc=utc(), documents=docs, evidence={str(p): sha(p) for p in paths},
               status='VERIFIED_ORIGINAL_W2_AND_DFT_TRAINING_METADATA',
               dataset=mount['dataset'], version=mount['dataset_version'], members=mount['mounted']['members'],
               dft_steps=training['steps'], checkpoint_bytes_verified_on_mac=False,
               metrics=0, new_jobs=0, gpu_hours=0, mac_audio_bytes=0)
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/RECONCILE_v23.md')
with doc.open('a') as stream:
    stream.write('\n## ' + receipt['utc'] + ' — original W.2 and DFT completion\n\n'
                 'This supersedes earlier pending wording; all original v22/v23 rows and evidence remain preserved.\n\n'
                 '| Item | State | Evidence |\n|---|---|---|\n'
                 '| D-0; Phase R; provenance; v22 research/validity/designs/baselines | DONE | Existing committed reports and original analysis/audit hashes rechecked in receipt below. |\n'
                 '| W.1 paired sampler/bounds | DONE | Original two 77-step traces passed; CUDA cause remains unknown. |\n'
                 '| W.2 private versioned dataset and mounted bytes | DONE | `' + str(mount_path) + '`, SHA256 `' + sha(mount_path) + '`; ' + str(receipt['members']) + ' verified members, version ' + str(receipt['version']) + '. |\n'
                 '| W.3 literature/outline and encoder-X contracts | DONE for preparation | Original 13/13 remote contracts; pinned-weight profile/F1 integration still pending. |\n'
                 '| Native-dev I/O and CPU evaluation compatibility | DONE | Original 64-source/448-variant I/O PASS and 112 contracts. |\n'
                 '| DFT CPU training | DONE | `' + str(training_path) + '`, SHA256 `' + sha(training_path) + '`; ' + str(training['steps']) + ' fixed steps; final adapter bytes must still be checked on Kaggle before use. |\n'
                 '| FGD CPU training; both F0 quality gates; F0.2 | IN PROGRESS | Original FGD retained; no quality result or gate verdict. |\n'
                 '| GPU recovery | NOT STARTED | Preserve the in-flight CPU pair; no repeat of a completed pilot. W.1 settings remain required if a future diagnosed GPU recovery is needed. |\n'
                 '| Pareto frontier | IN PROGRESS | Original third owner COMPLETE, missing metadata only; no rescoring. |\n'
                 '| W.4/W.5/W.6 and ongoing operations | IN PROGRESS | Eight-profile scope, disk guard, Kaggle-only compute, original watcher/accounting retained. |\n'
                 '| F1/G-F1/ablations/seeds/type robustness/fANOVA; V.6 switch | NOT STARTED | Independent F0 gates still closed; existing dev latents retained. |\n'
                 '| F2 freeze/prereg/final report | NOT STARTED | F1 remains gated; fresh-test scoring forbidden. |\n\n'
                 'Receipt: `' + str(dest / 'receipt.json') + '`. No duplicate authorization, job, model call, sealed metric or statistical analysis.\n')
progress('RESULT v23/W2 DONE and DFT CPU fixed-step training DONE; quality remains pending; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 close W2 mount and verify original DFT final metadata',
           'Bind final-only DFT F0 rendering to the original CPU checkpoint and whole-source plan; collect original FGD final metadata when COMPLETE; resume only missing Pareto seals. F1/F2 remain gated.', [dest, doc])
print(json.dumps(receipt), flush=True)
