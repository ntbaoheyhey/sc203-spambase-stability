"""Continue the 58 retained tracks from private EXT-r3 on the source owner's account."""
import hashlib
import json
import sys
from pathlib import Path
from devfit32_inputs_v34 import OUT
from kaggle_v34 import program,submit,collect

if __name__=='__main__':
    owner='vanthinhh';name='sc203-c3-v34-ext-resume-r1'
    if sys.argv[1]=='collect':
        collect(owner,name,{'result.json'},'c3-v33-ext-clean',OUT/'ext_v34'/name)
        result = OUT/'ext_v34'/name/'result.json'
        if result.exists():
            from ext_catalog_v34 import update_catalog
            update_catalog(result, OUT/'ext_v34'/'license_retained.csv')
    else:
        folder=OUT/'jobs/c3-v33-ext-clean-r3'
        p=folder/'collected/c3-v33-ext-clean/result.json'
        prev=json.loads(p.read_text())
        assert prev['n_complete']==58 and prev['status']=='PARTIAL_CHECKPOINT'
        sample=prev['items'][0]
        raw=json.loads((p.parent/'items'/sample['source_id']/'record.json').read_text())
        source=Path('src/lanes/c3/stage_ext_v33.py')
        spec={k:prev[k] for k in ('dataset','license','split','usage')}
        spec.update(seed=20261120,short_source_policy='exclude_below_30s_before_outcomes',
                    archive=dict(url='https://zenodo.org/records/3338373/files/musdb18hq.zip?download=1',
                                 bytes=22656664047,md5='12d4f2ecd55245a4688754dd76363103'),
                    source_hashes={str(source):hashlib.sha256(source.read_bytes()).hexdigest()},
                    files={str(source):source.read_text()},
                    resume=dict(kernel_ref=owner+'/sc203-c3-v33-ext-clean-r3',result_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
                                source_hashes=raw['source_hashes'],local_result_path=str(p.relative_to(Path.cwd())) if p.is_absolute() else str(p)),
                    transport=dict(chunk_bytes=64*1024*1024,max_requests=2048,max_failures=6,max_seconds=36000))
        submit(owner,name,program(Path('src/lanes/c3/ext_checksum_v34.py'),spec,'ext'),
               kernels=[spec['resume']['kernel_ref']],timeout=43200,internet=True)
