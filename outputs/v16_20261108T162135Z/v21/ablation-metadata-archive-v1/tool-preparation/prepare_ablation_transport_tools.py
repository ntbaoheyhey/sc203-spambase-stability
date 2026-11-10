"""Prepare metadata-only transport for the four original dev1 ablation owners."""
import hashlib
import json
from pathlib import Path
import py_compile
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

reenter()
root = Path('outputs/v16_20261108T162135Z/v21/ablation-metadata-archive-v1')
dest = root/'tool-preparation'
assert not dest.exists()
progress('PRE-STEP R/ablation metadata transport preparation: authority=AUTHORIZATION.md fix-3 and original Phase R collection; duplicate check=original ablation dev1 owners have no collection receipts or live collectors; account=none/GPU=0. Adapt the tested byte-preserving codec transport to exact ablation summaries. No scorer, audio or model is executed.')
local = Path('.qa/v21/scripts')
worker = (local/'codec_metadata_export_worker_v2.py').read_text()
worker = worker.replace("not name.startswith('codec-score-run1400-4part-')", "name not in {'ablation-score-1-'+str(i) for i in range(1, 5)}")
worker = worker.replace('codec/result.json', 'ablation-scored/result.json')
worker = worker.replace("if expected - actual or extra != allowed_extra:", "if expected - actual or not extra.issubset(allowed_extra):")
worker = worker.replace("if not source.is_file():raise ValueError('Original metadata is not a regular file')", "if source.is_symlink() or not source.is_file():raise ValueError('Original metadata is not a regular file')")
worker = worker.replace('The original diagnostic proved a single mount-added file on each owner.', 'The prior codec transport diagnosed the platform-only __output__.json member.\n    # This new transport accepts its presence or absence, records its exact bytes\n    # by hash, and still requires every original terminal-listing member.')
worker = worker.replace("output='codec-metadata-export'", "output='ablation-metadata-export'")
imp = (local/'codec_metadata_import.py').read_text()
imp = imp.replace('from codec_metadata_export_worker import', 'from ablation_metadata_worker import')
imp = imp.replace("not owner.startswith('codec-score-run1400-4part-')", "owner not in {'ablation-score-1-'+str(i) for i in range(1, 5)}")
imp = imp.replace('codec/result.json', 'ablation-scored/result.json')
export_tests = (local/'test_codec_metadata_export.py').read_text().replace('codec_metadata_export_worker', 'ablation_metadata_worker').replace('codec-score-run1400-4part-1', 'ablation-score-1-1').replace('codec/result.json', 'ablation-scored/result.json')
import_tests = (local/'test_codec_metadata_import.py').read_text().replace('codec_metadata_export_worker', 'ablation_metadata_worker').replace('codec_metadata_import', 'ablation_metadata_import').replace('codec-score-run1400-4part-1', 'ablation-score-1-1').replace('codec/result.json', 'ablation-scored/result.json')
recovery_tests = (local/'test_codec_metadata_export_v2.py').read_text().replace('codec_metadata_export_worker_v2', 'ablation_metadata_worker').replace('test_codec_metadata_export import', 'test_ablation_metadata_export import')
pin = (local/'pin_original_codec_metadata.py').read_text()
pin = pin.replace("'v21/codec-metadata-archive-v1'", "'v21/ablation-metadata-archive-v1'")
pin = pin.replace("assert name.startswith('codec-score-run1400-4part-') and spec['account']=='aajayagh'", "assert name in {'ablation-score-1-'+str(i) for i in range(1, 5)}")
pin = pin.replace("'scripts/v20/kaggle_job.py collect' in line", "'collect-json' in line")
pin = pin.replace('codec/result.json', 'ablation-scored/result.json')
pin = pin.replace("assert summary is not None and summary['status']=='COMPLETE_DESCRIPTIVE'", "assert summary is not None and summary['status']=='COMPLETE'")
pin = pin.replace("assert summary['cohort']=='run1400' and summary['selection'] is False", "assert summary['official_split']=='train' and summary['sources']==5")
pin = pin.replace('account=aajayagh, CPU/GPU=0.', "account='+spec['account']+', CPU/GPU=0.")
pin = pin.replace("assert remote.metadata.is_private", "assert remote.metadata.is_private and remote.metadata.current_version_number == saved['version']")
pin = pin.replace("gpu_hours=0)", "gpu_hours=0, account=spec['account'])")
files = {'ablation_metadata_worker.py': worker, 'ablation_metadata_import.py': imp,
         'test_ablation_metadata_export.py': export_tests, 'test_ablation_metadata_import.py': import_tests,
         'test_ablation_metadata_auxiliary.py': recovery_tests, 'pin_original_ablation_metadata.py': pin}
dest.mkdir(parents=True)
for name, source in files.items():
    path = local/name
    assert not path.exists()
    path.write_text(source)
    py_compile.compile(str(path), doraise=True)
    shutil.copyfile(path, dest/name)
with (dest/'tests.log').open('x') as stream:
    result = subprocess.run(['python3', '-m', 'unittest', '-v',
        'test_ablation_metadata_export', 'test_ablation_metadata_import',
        'test_ablation_metadata_auxiliary.RecoveryTests'], cwd=local,
        stdout=stream, stderr=subprocess.STDOUT)
assert result.returncode == 0, 'Inspect preserved tests before repair; no remote job was submitted'
record = dict(utc=utc(), status='PREPARED_EXACT_ORIGINAL_ABLATION_METADATA_TRANSPORT',
    source_hashes={name:sha(local/name) for name in files},
    tests=24, test_log_sha256=sha(dest/'tests.log'),
    original_owner_names=['ablation-score-1-'+str(i) for i in range(1,5)],
    mount_auxiliary_policy='Only optional root __output__.json; record SHA256 separately; never import as original metadata; missing, changed summary, or any other unexpected metadata refuses export.',
    precedent='outputs/v16_20261108T162135Z/v21/codec-metadata-archive-v2/preparation/receipt.json',
    metric_calls=0, audio_files=0, model_calls=0, gpu_hours=0, new_jobs=0)
(dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
shutil.copyfile(__file__, dest/Path(__file__).name)
progress('RESULT R/ablation metadata transport preparation: 24 integrity tests PASS; preserve original jobs and exact original terminal inventory; evidence='+str(dest/'receipt.json'))
checkpoint('v21 prepare tested original ablation metadata transport',
    'Pin each terminal original dev1 ablation owner once, then prepare and submit one owner-local CPU metadata archive; no active collector or sealed result may be duplicated.', [dest])
print(json.dumps(record), flush=True)
