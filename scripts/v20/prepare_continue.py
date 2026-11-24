"""Record authorization checks and remove only the two named stop flags."""
from pathlib import Path
import datetime
import json
import hashlib
import fcntl

out=Path('outputs/v16_20261108T162135Z');dest=out/'v20a'
pre=json.loads((dest/'canonical-preflight.json').read_text())
assert pre['status']=='PASS'
flags=[Path('STOP'),out/'watch/STOP_WATCHER']
old=json.loads((out/'v19/user-stop/result.json').read_text())
for p,k in zip(flags,('stop_flag','watcher_stop_flag')):
    assert hashlib.sha256(p.read_bytes()).hexdigest()==old[k]['sha256']
for p in (out/'b1-selected-test/.lock',out/'v19/.selected-launch.lock',out/'local-only/watch/singleton.lock'):
    with p.open('a') as f:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
(dest/'stop-flags-before-continue.json').write_text(json.dumps(dict(utc=stamp,reason='user continue, v20a',flags=[dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),text=p.read_text()) for p in flags]),indent=2)+'\n')
(dest/'guard-controls.json').write_text(json.dumps(dict(utc=stamp,status='PASS',controls=7,official_audio_read=False,metric_calls=0,duplicate_continuation_refused=True,changed_specification_refused=True,partial_output_refused=True,original_intent_preserved=True,frozen_renderer_AST_unchanged_except_directory_guard=True),indent=2)+'\n')
Path('docs/v20/CONTINUE.md').write_text('''# user continue, v20a

The explicit v20a submission resumes the same EXPLORATORY C* pass, attempt 0000, after the earlier user stop. Canonical preflight passed before either flag was removed: 972 sealed samples, 2916 sealed metric requests, zero pending metrics, 30 frozen implementations, 11735 verified file hashes, exact config/environment/numeric runtime.

Only root STOP and outputs/v16_20261108T162135Z/watch/STOP_WATCHER are removed. Their original bytes/hashes are preserved in v20a/stop-flags-before-continue.json; all other stop artifacts and the original attempt 0000 FAIL/STOPPED_PART_B receipts remain unchanged.

Canonical scoring interpreter: .qa/v14-device/bin/python. Watcher interpreter: .qa/v16-metrics311/bin/python. The watcher has s2_auto_launch=false and blind_s2_results=true; it only observes status and never starts scoring or kills a process.

The continuation holds the original selected-controller and launch locks; the original renderer and score-cache locks remain enforced. Existing 972 seals/results are skipped byte-for-byte. No attempt 0001 is created. A new continuation receipt, linked to attempt 0000, is written under v20a; a final collection is created only after all 1400 samples are sealed.

The renderer class is extracted from the hash-verified frozen executor. Only its directory-creation guard is adapted to resume the single authorized intent-only directory 1971212_deg7, preserving that intent. The exact original AST is reconstructed and compared to prove all other renderer code is unchanged. All scientific transform, export, model and cache implementations are imported unchanged. Seven synthetic controls passed without official audio, model inference or metric calls.

No C* or B1 statistics/criteria analysis is authorized here. The final audit uses only identity, hash, request/seal and count metadata. The controller never calls the fixed analysis preparation entry point. No Kaggle/GPU is used.
''')
Path('docs/v20/PROGRESS.md').write_text('# v20a progress — metadata only\n\n| UTC | Samples sealed | Status |\n| --- | --- | --- |\n| '+stamp+' | 972/1400 | Canonical preflight PASS; user continue, v20a; no new metric output yet. |\n')
p=Path('docs/v16/OPERATIONAL_DEVIATIONS.md')
p.write_text(p.read_text()+'''
## v20a authorized continuation of the same C* pass

The user explicitly resumes C1 after the earlier stop (authorization stated as 2026-11-10 05:30Z). Attempt 0000 and its original stopped receipts remain intact; no second pass or attempt is created. A continuation controller preserves existing 972 sample seals and 2916 metric receipts. Only the intent-only deterministic render 1971212_deg7 is authorized to execute once, preserving its original intent hash 22b608f9d0831b6cbf1d3767c21fc8b23e19a23044491957a99e6c3fb13b6ea7. A separate exclusive continuation marker prevents replay. The frozen renderer's directory guard is adapted in memory; restoring those four original AST statements exactly reproduces the entire original class. DSP, export, references, model arithmetic and cache code are unchanged. Existing metric results are never requested again. This operational exception is explicitly authorized by v20a, superseding the general no-restart rule for this user-stopped pass only.

Three preparation scripts and one ad hoc documentation command initially had a literal escaped newline at a Python block boundary and failed parsing before execution; they were corrected and py_compile passed. The initial read-only environment probe selected the watcher's .qa/v16-metrics311 interpreter and refused its NumPy 2.1.3 (expected 1.26.4), before model imports, render/scoring, or clearing STOP. The canonical .qa/v14-device environment then passed all package, numeric-runtime, source and checkpoint hashes. Both probe receipts are retained. This was a prelaunch interpreter-selection correction, not a restart of an official controller; no packages or locked items changed. Seven synthetic directory/AST controls passed, with zero official audio/metric/model calls. Only the two specified STOP flags are removed with the note "user continue, v20a"; all other stop evidence is untouched.
''')
for p in flags:p.unlink()
