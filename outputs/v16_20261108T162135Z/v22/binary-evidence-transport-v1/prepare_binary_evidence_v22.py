"""Prepare non-expanding private metadata transport, preserving every original."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import time

sys.path[:0] = ['.qa/v21/scripts', 'scripts/v21', 'src']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from stage_original_metadata_v22 import restore
from sonic_panel.fgd_contracts import require_codec_branch

reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base/'v22/binary-evidence-transport-v1'
assert not dest.exists()
audit = base/'v22/phase-r-combined-v1/audit.json'
analysis = audit.with_name('analysis.json')
require_codec_branch(dict(path=str(audit), sha256=sha(audit)), dict(path=str(analysis), sha256=sha(analysis)))
original = read(base/'v22/blend-metadata-transport-v1/manifest.json')
prior = base/'v22/metadata-verifier-cancel-diagnosis-v1/receipt.json'
cancel = read(prior)
assert cancel['observation']['observed_lines'] == 1 and Path(cancel['log']['path']).read_text() == '[]'
paths = {audit, analysis, *[Path(p['path']) for p in read(audit)['evidence']]}
paths.update(base/'v21/fgd-data-v2'/name for name in ['fgd-train.json','fgd-dev.json','fgd-select.json','audit.json'])
paths.update([base/'v21/fgd-lfs-v2/expected.json', base/'v21/fgd-train-cache-layout-v1/plan.json'])
for path in paths:
    assert subprocess.check_output(['git','show','HEAD:'+str(path)]) == path.read_bytes()
progress('PRE-STEP v22/non-expanding evidence transport: authority=v22 5e, private SC203 asset provisioning and open Phase R codec branch; duplicate check=cancelled original verifier, empty original log, original uploaded dataset and seals retained; account=none/GPU=0. Prepare a distinct .bin transport for original baseline metadata and full Phase R gate evidence. Cancellation cause is unknown; avoid automatic tar expansion and tens of thousands of mounted files using the proven offline-wheels .bin convention. No model/audio/metric call or repeated scientific work.')
dest.mkdir(parents=True)
archive = Path('.qa/v21/f0-gate-evidence-v22.bin')
assert not archive.exists()
pins = [dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(paths)]
with tarfile.open(archive,'x:gz',compresslevel=6) as handle:
    for pin in pins:
        info = tarfile.TarInfo(pin['path']); info.size,info.mode,info.mtime = pin['bytes'],0o644,0
        with Path(pin['path']).open('rb') as stream: handle.addfile(info,stream)
listing = dest/'f0-members.json'
listing.write_text(json.dumps(dict(schema='sc203-original-train-dev-metadata-v22',
    purpose='Full original Phase R gate evidence and frozen FGD train manifests; compatible metadata-only container',
    files=pins,scientific_metric_calls=0,audio_files=0,model_files=0),indent=2)+'\n')
f0archive = dict(name='f0-gate-evidence.bin',source=str(archive),bytes=archive.stat().st_size,sha256=sha(archive))
f0members = dict(name='f0-members.json',source=str(listing),bytes=listing.stat().st_size,sha256=sha(listing))
start = time.monotonic()
checked = restore(archive,f0archive,listing,f0members,Path('.qa/v21/f0-evidence-stage-v22'))
checked['wall_seconds'] = time.monotonic()-start
baseline_archive = dict(original['files'][0],name='baseline-original-metadata.bin')
baseline_members = dict(original['files'][1],name='baseline-members.json')
files = [baseline_archive,baseline_members,f0archive,f0members]
for pin in files:
    assert Path(pin['source']).stat().st_size == pin['bytes'] and sha(pin['source']) == pin['sha256']
manifest = dict(utc=utc(),status='VERIFIED_NONEXPANDING_ORIGINAL_EVIDENCE_TRANSPORT',owner='lquangnhtt',
    dataset='lquangnhtt/sc203-v22-evidence-binary-20261111',files=files,total_bytes=sum(p['bytes'] for p in files),
    f0_stage=checked,original_baseline_transport=dict(path=str(base/'v22/blend-metadata-transport-v1/manifest.json'),sha256=sha(base/'v22/blend-metadata-transport-v1/manifest.json')),
    cancelled_verifier=dict(path=str(prior),sha256=sha(prior)),metric_calls=0,model_calls=0,audio_files=0,gpu_hours=0,
    previous_resources_preserved=True,remedy='Use .bin names to prevent automatic tar expansion; verify exact bytes and members inside each consuming job')
(dest/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## '+utc()+' — original metadata verifier cancellation diagnosed to available evidence\n\n- Item: original private CPU verifier is CANCEL_ACKNOWLEDGED; output-list API returned HTTP400 and the independent log stream returned an empty JSON list. No worker result or metric output is observed; the exact platform cause is unknown.\n- Evidence: `'+str(prior)+'`; original dataset, kernel and all receipts retained.\n- Attempts: original verifier and two distinct read-only observations; no repeated science.\n- Next alternative: new private non-expanding .bin transport, using the already proven offline-wheel naming convention, with complete member/hash verification; original full 33,096-file dataset remains unchanged. Preparation: `'+str(dest/'manifest.json')+'`. This addresses mount fanout as a possible infrastructure factor, not a proven root cause.\n- User decision: none for this allowed private alternative; no integrity or gate waiver.\n')
with Path('docs/v22/RECONCILE_v22.md').open('a') as stream:
    stream.write('\n## '+utc()+' — current unfinished boundary\n\n| Item | State | Evidence / next |\n|---|---|---|\n| Phase R complete common-support analysis/report | DONE | `docs/v22/PHASE_R_FINAL.md`; original 100-source codec branch verified |\n| Baseline M1/B1-0, research and metric validity | DONE | Existing sealed reports retained |\n| Shared F0 sigma | IN PROGRESS | Original 320-array transfer only; no repeated model or score |\n| Matched FGD/DFT code and pinned synthetic contracts | DONE | Existing paired and DFT runtime receipts |\n| F0 actual train audio/EC cache and GPU feasibility | NOT STARTED | Reuse prepared 21-part layout; next bind smallest whole partition |\n| F0/F1/F2 quality gates | NOT STARTED | No training or quality pass inferred |\n| Blend metadata transport | IN PROGRESS | Original cancellation parked; binary alternative prepared |\n\nAll original authorizations remain single entries. New transport evidence: `'+str(dest/'manifest.json')+'`.\n')
progress('RESULT v22/non-expanding transport prepared: original metadata only, complete gate archive verified; bytes='+str(manifest['total_bytes'])+'; evidence='+str(dest/'manifest.json'))
checkpoint('v22 prepare binary evidence transport', 'Complete shared sigma; upload and verify the new private binary evidence transport, then bind the first whole-source CPU train cache owner.', [dest,'docs/v21/BLOCKED.md','docs/v22/RECONCILE_v22.md'])
print(json.dumps(dict(status=manifest['status'],bytes=manifest['total_bytes'],f0_files=len(pins))),flush=True)
