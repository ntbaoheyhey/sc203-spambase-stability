"""Prepare code-only binding to the already verified combined cache dataset."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/exact-dataset-cache-route-v1'
assert not dest.exists()
original_prep = Path('.qa/v21/scripts/prepare_exact_pareto_owner_v23.py')
original_entry = Path('.qa/v21/scripts/exact_pareto_entry_v23.py')
manifest = base / 'v21/combined-cache-lq-v1/manifest.json'
metadata = manifest.with_name('verified.json')
runtime = manifest.with_name('runtime-verified.json')
for path in (manifest, metadata, runtime):
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
assert read(metadata)['status'] == 'VERIFIED_PRIVATE_CACHE_METADATA'
assert read(metadata)['manifest_sha256'] == sha(manifest)
assert read(runtime)['status'] == 'ALL_PRIVATE_CACHE_RUNTIMES_VERIFIED'
cache = read(manifest)
assert cache['dataset'] == read(metadata)['dataset']
pins = read(base / 'v21/metric-cache-v1/manifest.json')['files']
known = {row['name']: row for row in cache['files']}
assert all(all(row[key] == known[row['name']][key] for key in ('bytes', 'sha256')) for row in pins)
progress('PRE-STEP v23/existing combined-cache route: authority=W.6/5e; duplicate check=original combined dataset metadata and remote runtime certificates, no recovery intent or scientific replay; account=none/GPU=0. Correct inherited missing-model diagnosis: the already attached pinned-metric-wheels dataset contains both original metric models. Prepare only a scoped dataset-root route; preserve denied export grant and unsubmitted export bundle.')
dest.mkdir(parents=True)
shutil.copyfile(original_prep, dest / original_prep.name)
shutil.copyfile(original_entry, dest / original_entry.name)
entry = original_entry.read_text()
old = "cache_root = Path('/kaggle/input/notebooks') / route['metric_cache_ref'] / 'sc203-private-cache'"
new = "cache_root = Path('/kaggle/input/datasets') / route['metric_cache_dataset']"
assert entry.count(old) == 1
entry = entry.replace(old, new)
entry_path = Path('.qa/v21/scripts/exact_pareto_dataset_entry_v23.py')
assert not entry_path.exists()
entry_path.write_text(entry)
shutil.copyfile(entry_path, dest / entry_path.name)
prep = original_prep.read_text()
changes = [
    ("'-exact-r1-v23' if submitted else '-exact-v23'", "'-dataset-exact-r1-v23' if submitted else '-dataset-exact-v23'"),
    ("cache = BASE / 'metric-cache-export'\ncache_ref = read(pin(cache / 'submission.json')['path'])['ref'].removeprefix('/code/')\ncache_result = pin(cache / 'collected/sc203-private-cache/result.json')",
     "cache_result = pin(BASE.parent / 'v21/combined-cache-lq-v1/manifest.json')\ncache_ref = read(cache_result['path'])['dataset']\ncache_metadata = read(pin(BASE.parent / 'v21/combined-cache-lq-v1/verified.json')['path'])\nassert cache_metadata['dataset'] == cache_ref and cache_metadata['manifest_sha256'] == cache_result['sha256']\nassert cache_metadata['status'] == 'VERIFIED_PRIVATE_CACHE_METADATA'"),
    ("assert len(wheel_refs) == 1", "assert len(wheel_refs) == 1 and wheel_refs[0] == cache_ref"),
    ("Static review also found missing metric-model input; attach the original byte-verified cache export and scope unchanged model/ViSQOL discovery.",
     "Reuse the already mounted combined model/wheel dataset, with original manifest size/hash pins; scope unchanged model/ViSQOL discovery. The inherited missing-model diagnosis is corrected by the original combined-cache manifest."),
    ("entry_file = dest / 'exact_pareto_entry_v23.py'\nshutil.copyfile('.qa/v21/scripts/exact_pareto_entry_v23.py', entry_file)",
     "entry_file = dest / 'exact_pareto_dataset_entry_v23.py'\nshutil.copyfile('.qa/v21/scripts/exact_pareto_dataset_entry_v23.py', entry_file)"),
    ("compact_ref=compact_ref, metric_cache_ref=cache_ref", "compact_ref=compact_ref, metric_cache_dataset=cache_ref"),
    ("from exact_pareto_entry_v23 import main", "from exact_pareto_dataset_entry_v23 import main"),
    ("if cache_ref not in kernels:\n    kernels.append(cache_ref)", "assert cache_ref in meta['datasets']"),
]
for before, after in changes:
    assert prep.count(before) == 1, before
    prep = prep.replace(before, after)
prep_path = Path('.qa/v21/scripts/prepare_dataset_exact_pareto_owner_v23.py')
assert not prep_path.exists()
prep_path.write_text(prep)
shutil.copyfile(prep_path, dest / prep_path.name)
receipt = dict(utc=utc(), status='PREPARED_EXISTING_DATASET_ROUTE', documents=docs,
    dataset=dict(ref=cache_ref if False else cache['dataset'], version=read(metadata)['version']),
    manifest=dict(path=str(manifest), sha256=sha(manifest)),
    runtime=dict(path=str(runtime), sha256=sha(runtime)),
    original_entry_sha256=sha(original_entry), changed_entry_sha256=sha(entry_path),
    root_expression_before=old, root_expression_after=new,
    correction='Models were already in the attached combined dataset; adding a foreign export was unnecessary.',
    metrics=0, tests_run=0, jobs=0, downloads=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
report = Path('docs/v23/BLEND_EXECUTION_PARALLEL.md')
with report.open('a') as stream:
    stream.write('\n## ' + receipt['utc'] + ' — reuse existing model dataset\n\n'
        'The original combined-cache manifest proves that the mounted pinned-metric-wheels dataset already includes both model files, with the same sizes and SHA256 as metric-cache-export. The earlier missing-model diagnosis was incorrect. The attempted private export grant returned HTTP403 and is parked without a second write. The unsubmitted export-bound recovery remains preserved. A separately named binding uses the existing dataset root and the unchanged stage-cache size/hash checks; the 34-test exact render transport and frozen request ownership are retained. This does not claim a new test run or new quality result. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/existing combined-cache route prepared; no remote job, download or test; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reuse verified existing Pareto model dataset',
    'Prepare a distinct dataset-exact original owner binding; verify existing private datasets and source kernels, then submit the first unique pre-metric recovery. Preserve original F0 gates and all seals.', [dest, report])
print(json.dumps(dict(status=receipt['status'], preparer=str(prep_path), entry=str(entry_path))), flush=True)
