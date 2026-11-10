"""Bind the tested importer to original ablation metadata transfers."""
import json
from pathlib import Path
import py_compile
import shutil
import sys

sys.path.insert(0,'scripts/v21')
from phase_r_step import reenter,progress,checkpoint,read,sha,utc

reenter()
root = Path('outputs/v16_20261108T162135Z/v21/ablation-metadata-archive-v1')
dest = root/'import-preparation'
assert not dest.exists()
progress('PRE-STEP R/ablation metadata importer binding: authority=AUTHORIZATION.md fix-3; duplicate check=unique prepared original-owner transport and 24-test receipt; account=none/GPU=0. Reuse verified hash/inventory/import contracts without scoring.')
local = Path('.qa/v21/scripts')
source = (local/'collect_codec_metadata_archives.py').read_text()
source = source.replace('from codec_metadata_import import', 'from ablation_metadata_import import')
source = source.replace("'v21/codec-metadata-archive-v1'", "'v21/ablation-metadata-archive-v1'")
source = source.replace("EXPORT=BASE/'codec-metadata-export'", "EXPORT=None")
source = source.replace('codec-metadata-export', 'ablation-metadata-export')
source = source.replace('codec/result.json', 'ablation-scored/result.json')
source = source.replace("'.qa/v21/codec-metadata-archives'", "'.qa/v21/ablation-metadata-archives'")
source = source.replace("'scripts/v20/kaggle_job.py collect' in line", "'collect-json' in line")
source = source.split("if __name__=='__main__':")[0]
source += '''if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name', choices=['ablation-metadata-export-1-'+str(i) for i in range(1,5)])
    args = parser.parse_args()
    EXPORT = BASE/args.name
    collect()
'''
helper = local/'collect_ablation_metadata_archive.py'
assert not helper.exists()
helper.write_text(source)
py_compile.compile(str(helper),doraise=True)
dest.mkdir()
files = [local/name for name in ['ablation_metadata_worker.py','ablation_metadata_import.py','collect_ablation_metadata_archive.py']]
for path in files:
    shutil.copyfile(path,dest/path.name)
record=dict(utc=utc(),status='PREPARED_VERIFIED_ORIGINAL_METADATA_IMPORT',
    tests=24, prior_verified_tests=dict(path=str(root/'tool-preparation/receipt.json'),sha256=sha(root/'tool-preparation/receipt.json')),
    source_hashes={p.name:sha(p) for p in files}, original_metric_ownership_unchanged=True,
    metric_calls=0,audio_files=0,gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
progress('RESULT R/ablation importer prepared: original receipt identity and full member SHA256/size checks preserved; evidence='+str(dest/'receipt.json'))
checkpoint('v21 bind verified ablation metadata importer',
    'Collect each unique original-owner metadata transfer when complete, then import byte-identical seals before the single full-support Phase R audit.',[dest])
print(json.dumps(record),flush=True)
