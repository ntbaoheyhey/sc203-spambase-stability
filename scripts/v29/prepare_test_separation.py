"""Package all three fixed separators after the same-owner test stage completes."""
import argparse
import json
from pathlib import Path
import sys
sys.path[:0]=['scripts/v29','scripts/v25']
from package_localisation import package,sha
from prepare_t0 import unpack
from prepare_ear_pair import verified


def main():
    p=argparse.ArgumentParser();p.add_argument('separator',choices=['htdemucs','scnet_small','melband_kj'])
    p.add_argument('--attempt',type=int,choices=[1,2],default=1);args=p.parse_args()
    remedy=[]
    if args.attempt==2:
        assert args.separator=='melband_kj'
        previous=Path('outputs/v25/jobs/v29-test-melband-kj-r1')
        old=json.loads((previous/'manifest.json').read_text())
        assert old['status']=='ERROR' and old['end_utc']
        assert 'Keep exact TRAIN settings' in (previous/'kernel.log').read_text()
        assert not any('-record.json' in o['path'] or 'stems/' in o['path'] for o in old['outputs'])
        remedy=[previous/'manifest.json',previous/'kernel.log',Path('docs/v29/MEL_TEST_METADATA_REMEDY.md')]
    sp,sm,stage=verified('v29-test-stage-r1','v29-test-stage/result.json')
    rp,rm,runtime=verified('k0-stage-aajayagh-r1','k0-stage/result.json')
    proof_path=Path('outputs/v29/provenance/train_selection_residual_v29b.json')
    proof=json.loads(proof_path.read_text());candidate=next(r for r in proof['candidates'] if r['separator']==args.separator)
    template_path=Path(candidate['screen_result_path']).parents[2]/'run.py'
    template=unpack(template_path)
    files=template['files'].copy();worker=Path('scripts/v29/test_separator_worker.py');files[worker.name]=worker.read_text()
    assert all(files[name] and candidate['source_hashes'][name]==template['spec']['source_hashes'][name]
        for name in ['separator_adapters.py','scnet/SCNet.py','models/bs_roformer/mel_band_roformer.py'])
    analysis=Path('outputs/v25/provenance/analysis_wheels_aajayagh.json');a=json.loads(analysis.read_text())
    assert a['private_verified'] and a['archive_sha256']==template['spec']['analysis_wheels']['archive_sha256']
    spec=dict(entrypoint=worker.stem,separator=args.separator,source_ids=stage['source_ids'],
        stage_sha256=sha(sp),runtime_sha256=sha(rp),assets=stage['assets'],
        native_settings=candidate['settings'],wheels=template['spec']['wheels'],analysis_wheels=template['spec']['analysis_wheels'])
    package('v29-test-'+args.separator.replace('_','-')+'-r'+str(args.attempt),'test_separation',files,spec,
        [worker,Path('scripts/v29/prepare_test_separation.py'),sp,rp,template_path,analysis,*remedy],
        [sm['kernel_ref'],rm['kernel_ref']],[a['ref']],gpu=True,owner='aajayagh',result_root='v29-test-separation',timeout=7200,
        attempt=args.attempt,previous_failed_ref=old['kernel_ref'] if args.attempt>1 else None)


if __name__=='__main__':main()
