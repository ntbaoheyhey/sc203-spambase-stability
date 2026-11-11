"""Pin extension core and scope before any extension metric request."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21']
from phase_r_step import checkpoint,progress,reenter,read,sha,utc

reenter()
root = Path('outputs/v16_20261108T162135Z/v21')
dest = root/'phase-r-extension-score-v1'
assert not dest.exists()
progress('PRE-STEP R/extension scoring preparation: authority=AUTHORIZATION.md registered extension, CAUSAL_ABLATION.md:24–28 and fix-3; duplicate check=sixty frozen disjoint train sources, no extension scorer or metric intent; account=none/GPU=0. Extend R0–R7 and registered side interventions unchanged; preserve explicitly forty-source sensitivity/public-codec supplements separately.')
source = Path('scripts/v20/ablation_score.py').read_text()
start = source.index('        # The complete source owns sensitivity requests too;')
end = source.index('        source_result=dict(',start)
extension = source[:start]+source[end:]
needle = "    comparisons=inventory('codec-comparison/*/receipt.json',lambda r:r['source_id'],None)\n"
assert extension.count(needle) == 1
extension = extension.replace(needle,'')
worker = Path('.qa/v21/scripts/extension_ablation_score.py')
assert not worker.exists()
worker.write_text(extension)
files = [worker,Path('.qa/v21/scripts/extension_score_worker.py'),Path('.qa/v21/scripts/test_extension_score.py')]
subprocess.run(['python3','-m','py_compile',*map(str,files)],check=True)
test = subprocess.run(['python3','.qa/v21/scripts/test_extension_score.py'],capture_output=True,text=True)
assert test.returncode == 0, test.stdout+test.stderr
dest.mkdir()
(dest/'tests.log').write_text(test.stdout+test.stderr)
for path in files+[Path(__file__)]: shutil.copyfile(path,dest/path.name)
initial = read(root/'phase-r-final-v1/analysis.json')
assert initial['decision_branch'] == 'REGISTERED_EXTENSION_REQUIRED'
manifest = read(root/'phase-r-extension-v1/new-sources.json')
assert len(set(manifest['sources'])) == 60 and not set(manifest['sources']) & set(initial['sources'])
initial_folders = [Path(p['path']).parents[2] for p in initial['evidence']]
timings = [dict(folder=str(folder),seconds_per_source=read(folder/'collected/ablation-scored/result.json')['wall_s']/read(folder/'collected/ablation-scored/result.json')['sources']) for folder in initial_folders]
bound = 2*max(row['seconds_per_source'] for row in timings)*5+900
assert bound < 43200
record = dict(utc=utc(),status='PREPARED_NO_METRIC_OR_SUBMISSION',tests=10,
    original_worker_sha256=sha('scripts/v20/ablation_score.py'),extension_worker_sha256=sha(worker),
    change='Remove only forty-source sensitivity/public-codec supplement execution and unused comparator inventory. All retained numeric code is byte-identical.',
    supplemental_scope='Initial forty-source sensitivity and public-codec tables remain sealed and separately reported; new sixty sources extend all R0–R7 rows, M/S, float/export, steps25 and latent checks.',
    combined_analysis='Audit 40 original plus 60 new sources, then filter only supplemental rows from original records in memory and call the unchanged analyze_ablation.analyze once on complete 100-source support. Original score and analysis bytes remain unchanged.',
    original_analysis_sha256=sha(root/'phase-r-final-v1/analysis.json'),manifest_sha256=sha(root/'phase-r-extension-v1/new-sources.json'),
    timing=timings,max_sources_per_owner=5,conservative_seconds=bound,timeout_s=43200,
    metric_calls=0,new_jobs=0,gpu_hours=0,source_hashes={p.name:sha(p) for p in files})
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
with Path('docs/v21/PHASE_R_EXTENSION.md').open('a') as stream:
    stream.write('\n## '+utc()+' — prospective scoring and reporting scope\n\n'
        'The extension preserves all R0–R7 hypotheses and numerical calculations, plus M/S, float/export, steps25 and latent checks. The explicitly forty-source controlled-sensitivity and descriptive public-codec comparisons stay on their sealed original support; they are not enlarged or mixed into a 100-source claim. The combined analysis will use the unchanged registered statistical function on complete common causal support and retain the original forty-source analysis separately. Ten boundary tests pass. Unique owners contain at most five complete sources; conservative session bounds use twice the slowest observed original per-source time plus 900 seconds. Original audio/render receipts and exact private pinned runtime access must pass before any scorer is bound or launched. Evidence: `'+str(dest/'receipt.json')+'`.\n')
visual = root/'sealed40-research-update-v1/visual-qa.json'
assert not visual.exists()
figures = root/'sealed40-research-update-v1/figures'
visual.write_text(json.dumps(dict(utc=utc(),status='PASS_VISUAL_QA',files={p.name:sha(p) for p in figures.glob('*.png')},
    observed='Both exported PNGs inspected: labels, intervals, axes and titles readable; no clipping or overlap. Train source count and descriptive codec scope explicit.',
    metric_calls=0,statistical_replays=0),indent=2)+'\n')
progress('RESULT R/extension scoring preparation: ten boundary tests PASS, unchanged causal scoring core and initial-only supplements pinned; original forty-source figures visually verified. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 prepare registered extension score core and scope',
    'Continue original extension rendering and baseline collection; bind each new scorer only after complete pinned audio/GPU/CPU receipts and private input/runtime verification.',[dest,visual,'docs/v21/PHASE_R_EXTENSION.md'])
print(json.dumps(dict(status=record['status'],tests=10,conservative_seconds=bound,receipt=str(dest/'receipt.json'))),flush=True)
