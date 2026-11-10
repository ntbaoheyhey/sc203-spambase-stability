"""Bind unchanged verified importer to the single diagnosed transport owner."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0,'scripts/v21')
from phase_r_step import reenter,progress,checkpoint,read,sha,utc

reenter()
root = Path('outputs/v16_20261108T162135Z/v21')
prior = root/'codec-metadata-archive-v1/import-preparation/receipt.json'
assert subprocess.check_output(['git','show','HEAD:'+str(prior)]) == prior.read_bytes()
record = read(prior)
for name, digest in record['source_hashes'].items():
    assert sha(Path('.qa/v21/scripts')/name) == digest
dest = root/'codec-metadata-archive-v2/import-preparation'
assert not dest.exists()
wrapper = Path('.qa/v21/scripts/collect_codec_metadata_archives_v2.py')
subprocess.run(['python3','-m','py_compile',str(wrapper)],check=True)
progress('PRE-STEP R/metadata recovery import binding: authority=AUTHORIZATION.md fix-3; duplicate check=single original transport recovery and no new source scorer; account=none/GPU=0. Reuse unchanged seven-test verified importer; bind only the new recovery job/root and add live original-collector guard.')
dest.mkdir()
files = [Path('.qa/v21/scripts')/name for name in record['source_hashes']]+[wrapper]
for source in files:
    shutil.copyfile(source,dest/source.name)
receipt = dict(utc=utc(),status='PREPARED_VERIFIED_ORIGINAL_METADATA_IMPORT',
    tests=record['tests'],prior_verified_tests=dict(path=str(prior),sha256=sha(prior)),
    source_hashes={p.name:sha(p) for p in files},
    recovery_owner='codec-metadata-export-v2',original_metric_ownership_unchanged=True,
    metric_calls=0,audio_files=0,gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
progress('RESULT R/recovery import binding: original import source hashes unchanged, seven prior integrity tests reused; exact recovery wrapper compiled; evidence='+str(dest/'receipt.json'))
checkpoint('v21 bind verified importer to metadata transport recovery',
    'Collect codec-metadata-export-v2 when terminal, then execute the bound importer once; preserve original collectors and sealed metric ownership.',[dest])
print(json.dumps(dict(status=receipt['status'],evidence=str(dest/'receipt.json'))),flush=True)
