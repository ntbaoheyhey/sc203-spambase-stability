"""Seal the common-support analysis preparation without reading partial scores."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', '.qa/v21/scripts']
from phase_r_step import checkpoint, progress, reenter, sha, utc
from combined_phase_r_v22 import FOLDERS, DEST, PREPARATION

reenter()
out = PREPARATION.parent
assert not out.exists(), 'Preserve an existing preparation receipt'
assert not DEST.exists(), 'Reconcile an existing analysis before preparing another'
progress('PRE-STEP v22/complete combined Phase R preparation: authority=v22 R.2 and section 5e; duplicate check=existing exclusive preparation/analysis paths absent, prior started preparation retained; account=none/quota=0 GPU. Synthetic integrity tests only; no partial-support scientific summaries.')
out.mkdir(parents=True)
helpers = [Path('.qa/v21/scripts')/n for n in ('combined_phase_r_v22.py', 'test_combined_phase_r_v22.py', 'prepare_combined_phase_r_v22.py')]
subprocess.run(['python3', '-m', 'py_compile', *map(str, helpers)], check=True)
with (out/'tests.log').open('x') as stream:
    result = subprocess.run(['.qa/v14-device/bin/python', str(helpers[1]), '-v'], stdout=stream, stderr=subprocess.STDOUT)
assert result.returncode == 0, 'Inspect saved synthetic test failure before any actual audit'
text = (out/'tests.log').read_text()
assert 'Ran 14 tests' in text and text.rstrip().endswith('OK')
execution = [helpers[0], *map(Path, ('scripts/v20/analyze_ablation.py', 'scripts/v20/audit_ablation.py', 'scripts/v20/audit_metric_cache.py', 'scripts/v20/s2_lite.py'))]
for path in execution[1:]:
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == path.read_bytes()
for path in helpers:
    shutil.copyfile(path, out/path.name)
receipt = dict(utc=utc(), status='PREPARED_COMMON_SUPPORT_ANALYSIS', tests=14,
    test_log_sha256=sha(out/'tests.log'),
    execution_pins=[dict(path=str(p), sha256=sha(p)) for p in execution],
    archived_sources=[dict(path=str(out/p.name), sha256=sha(out/p.name)) for p in helpers],
    original_owner_count=len(FOLDERS), missing_collections=[p.name for p in FOLDERS if not (p/'metadata-collection.json').exists()],
    scientific_analysis_calls=0, metric_calls=0, gpu_hours=0,
    scope='Unchanged registered statistical function on 100 complete source clusters; original 40-source sensitivity/codec supplements retained separately')
with PREPARATION.open('x') as stream:
    json.dump(receipt, stream, indent=2)
    stream.write('\n')
with Path('docs/v22/RECONCILE_v22.md').open('a') as stream:
    stream.write('\n## '+receipt['utc']+' — combined analysis preparation complete\n\n'
        '| Item | State | Evidence |\n|---|---|---|\n'
        '| Common-support integrity and unchanged analysis entry point | DONE, preparation only | `'+str(PREPARATION)+'`; 14 synthetic tests |\n'
        '| Actual 100-source audit / analysis | NOT STARTED | Waiting for every original scorer collection; no partial summaries |\n'
        '\nThe entry point verifies original collection bytes, metric seals, runtime, source/variant ownership and original analysis inputs before opening an exclusive audit/analysis intent. It never modifies the registered statistical core or sealed results. Forty-source supplemental rows remain separate.\n')
progress('RESULT v22/combined analysis preparation: 14 synthetic integrity tests PASS; original scientific core unchanged; actual audit/analysis not run; evidence='+str(PREPARATION))
checkpoint('v22 prepare complete-support extension analysis',
    'Poll and collect the remaining original extension scorers; run combined audit then the unchanged analysis only after all 20 original owner receipts exist. Prepare paired DFT runtime meanwhile.',
    [out, 'docs/v22/RECONCILE_v22.md'])
print(json.dumps(dict(status=receipt['status'], missing_collections=receipt['missing_collections'], receipt=str(PREPARATION))), flush=True)
