"""Correct the local collector's assumption about the PQ certificate schema."""
import json
from pathlib import Path
import py_compile
import shutil
import sys
sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/resumed-collector-schema-fix-v1'
assert not dest.exists()
old = Path('.qa/v21/scripts/collect_resumed_pareto_results_v23.py')
target = old.with_name('collect_resumed_pareto_results_v2_v23.py')
assert not target.exists()
inputs = read(base / 'v20b/blend-score-p01-post-r1-v23/inputs.json')
pin = inputs['pq_execution_certificate']
assert sha(pin['path']) == pin['sha256']
cert = read(pin['path'])
assert cert['status'] == 'PASS_F0_PQ_LAUNCH_CONTRACTS'
assert cert['source_hashes'] == inputs['pq_execution_sources']
assert 'original_source_hashes' not in cert
progress('PRE-STEP v23/local collector schema repair: authority=W.6/5c fix-1; duplicate check=original COMPLETE p01 result and hashes already collected; account=none/GPU=0. PQ execution certificate binds execution sources; unlike blend certificate it has no original_source_hashes field. Preserve all original bytes; repair only local metadata validation, with no score or test rerun.')
body = old.read_text()
needle = "                        assert contract['original_source_hashes'] == original['source_hashes']"
assert body.count(needle) == 1
body = body.replace(needle, "                        if field == 'scoring_certificate':\n    " + needle)
target.write_text(body)
py_compile.compile(str(target), doraise=True)
dest.mkdir(parents=True)
for p in (target, Path(__file__)):
    shutil.copyfile(p, dest / p.name)
record = dict(utc=utc(), documents=docs, status='REPAIRED_LOCAL_CERTIFICATE_SCHEMA',
              certificate=pin, previous_sha256=sha(old), corrected_sha256=sha(target),
              remote_attempts=0, metric_calls=0, scientific_changes=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
progress('RESULT v23/local collector schema corrected; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 fix PQ collector certificate schema',
           'Finalize the original p01 collection from already downloaded JSON; submit only verified unique remaining owners and keep original F0 gates running.', [dest])
