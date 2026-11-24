"""Preserve pinned source bytes while committing their immutable packed bundle."""
import hashlib
import json
from pathlib import Path
import py_compile
import shutil
import subprocess
import sys

sys.path.insert(0,'scripts/v21')
from phase_r_step import checkpoint,progress,read,sha,utc
root=Path('outputs/v16_20261108T162135Z/v21')
dest=root/'baseline-source-materialization-repair-v1'
assert not dest.exists()
dest.mkdir()
staged=[p.decode() for p in subprocess.check_output(['git','diff','--cached','--name-only','-z']).split(b'\0') if p]
assert staged and all(p.startswith(('docs/v20/PROGRESS.md','docs/v21/',str(root),'outputs/v16_20261108T162135Z/v20b/baseline-score-dev1-part2/')) for p in staged)
backup=Path('.qa/v21/source-materialization-index-backup');backup.mkdir(exist_ok=False)
snapshots=[]
for path in staged:
    data=subprocess.check_output(['git','show',':'+path])
    saved=backup/path;saved.parent.mkdir(parents=True,exist_ok=True);saved.write_bytes(data)
    snapshots.append(dict(path=path,index_sha256=hashlib.sha256(data).hexdigest(),working_sha256=sha(path)))
progress('PRE-STEP 5e/local source-materialization repair: authority=AUTHORIZATION.md fix-1; duplicate check=baseline bundle/plan already prepared and unsubmitted, source hashes embedded in immutable packed run.py; account=none/GPU=0. Retain upstream whitespace and local source files byte-identically; no scientific changes.')
helper=Path('.qa/v21/scripts/prepare_baseline_score_parts.py')
before=helper.read_text()
needle="[local,folder])"
assert before.count(needle)==1
helper.write_text(before.replace(needle,"[local/'distribution.json',folder])"))
py_compile.compile(str(helper),doraise=True)
shutil.copyfile(helper,dest/'prepare_baseline_score_parts_exact_paths.py')
shutil.copyfile(__file__,dest/'reconcile_source_materialization.py')
record=dict(utc=utc(),status='LOCAL_SOURCE_MATERIALIZATION_RECONCILED',snapshots=snapshots,
    diagnosis='Unchanged upstream metric source includes whitespace. Expanded temporary files are kept locally, with every hash already pinned inside the immutable committed bundle; checkpoint only plan and packed inputs/script/spec.',
    changed_scientific_bytes=False,helper_before_sha256=hashlib.sha256(before.encode()).hexdigest(),helper_after_sha256=sha(helper),new_jobs=0,metric_calls=0)
(dest/'result.json').write_text(json.dumps(record,indent=2)+'\n')
subprocess.run(['git','restore','--staged','--',*staged],check=True)
paths=[p for p in staged if '/sources/' not in p and p not in ['docs/v20/PROGRESS.md','docs/v21/STATE.md','docs/v21/HANDOFF_v21.md']]
plan=root/'cache-lq-bootstrap-v1/distribution.json'
paths.extend([dest,plan.parent,root/'state-checkpoints/2026-11-10T221755.117458+0000/evidence.json'])
paths.extend(j['folder'] for j in read(plan)['jobs'])
progress('RESULT 5e/local materialization repair: upstream sources preserved, exact immutable bundles and pending bootstrap preparation reconciled without rerun; evidence='+str(dest/'result.json'))
checkpoint('v21 preserve pinned sources and checkpoint prepared jobs',
    'Verify shared-cache recipients and submit runtime-only dry-runs; verify/launch the prepared unique sirvesta128 baseline part. Continue original Phase R polling.',paths)
print(json.dumps(dict(status=record['status'],preserved_local_sources=sum('/sources/' in p for p in staged))))
