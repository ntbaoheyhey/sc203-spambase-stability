"""Preserve the rejected latent r1 and route its frozen spec through four mounts."""
import json
from pathlib import Path
import shutil
import sys

sys.path[:0] = ['scripts/v25', 'scripts/v24', 'scripts/v26', 'scripts/v28', 'scripts/v29']
from prepare_t0 import unpack
from prepare_k7_score_bundles import read, sha, routed_aggregate


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    old_folder=Path('outputs/v25/jobs/v26-k7-latent-owner-aggregate-r1')
    old=read(old_folder/'manifest.json')
    assert old['status']=='SUBMISSION_ABSENT_READBACK'
    assert old['submission_error']['http_status']==400
    assert old['submission_absence_readback']['status']=='ABSENT_IN_AUTHENTICATED_SC203_PROFILE'
    assert sha(old_folder/'run.py')==old['script_sha256']
    bundle=unpack(old_folder/'run.py');spec=bundle['spec'];files=bundle['files']
    assert spec['item']=='k7b' and len(spec['parts'])==64
    inputs=[Path(p['ref']) for p in old['inputs']]
    for pin in old['inputs']:assert sha(pin['ref'])==pin['sha256']
    inputs.extend([old_folder/'run.py',old_folder/'manifest.json',Path('scripts/v29/prepare_k7_owner_aggregate_remedy.py'),
                   Path('outputs/v29/provenance/dispatcher_k7_aggregate_recovery.json')])
    prepared=routed_aggregate('v26-k7-latent-owner-aggregate-r2',old['account'],files,spec,inputs,True)
    prepared['manifest']['attempt']=2
    prepared['manifest']['collect_roots']+=['k7-scale-scalars','k7-scale-finish']
    folder=Path('outputs/v25/jobs')/prepared['job'];folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(prepared['code'])
    for name,key in [('manifest.json','manifest'),('kernel-metadata.json','metadata')]:
        (folder/name).write_text(json.dumps(prepared[key],indent=2)+'\n')
    print(json.dumps(dict(job=prepared['job'],score_mounts=4,original_scores=64,submitted=False)))


if __name__=='__main__':main()
