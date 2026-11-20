"""Add authorized private viewers and verify only small output metadata."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import requests
from account_pool_c3 import grant_outputs,metadata
from kaggle_access import authenticate,output_pages


def main():
    parser=argparse.ArgumentParser();parser.add_argument('job');parser.add_argument('recipients',nargs='+')
    parser.add_argument('--result-only',action='store_true',help='Verify the complete result manifest hash and enumerate artifacts; do not download individual record JSONs')
    parser.add_argument('--allow-partial',action='store_true',help='Release only a separately verified positive latent prefix; retain PARTIAL_CHECKPOINT status')
    args=parser.parse_args()
    assert args.job.startswith('c3-v33-') and '/' not in args.job
    folder=Path('outputs/lanes/c3/jobs')/args.job;m=json.loads((folder/'manifest.json').read_text())
    assert m['status']=='COMPLETE' and m['private_verified']
    root=folder/'collected';result=root/m['result_path'];body=json.loads(result.read_text())
    if body['status']!='COMPLETE':
        proof_path=Path('outputs/lanes/c3/provenance')/(args.job+'_verified.json')
        proof=json.loads(proof_path.read_text())
        assert args.allow_partial and body['status']=='PARTIAL_CHECKPOINT'
        assert proof['status']=='VERIFIED_METADATA_PARTIAL' and proof['n_items']>0
        assert proof['result_sha256']==hashlib.sha256(result.read_bytes()).hexdigest()
    paths=[result] if args.result_only else result.parent.rglob('*.json')
    expected={p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    grants=grant_outputs(args.recipients,kernels=[m['kernel_ref']]);receipts=[]
    for recipient in args.recipients:
        api=authenticate(recipient);meta=metadata(api,'kernel',m['kernel_ref'])
        assert meta['private'] and meta['version']==m['version'] and meta['source_sha256']==m['script_sha256']
        checked=[];audio_files=0;tensor_files=0
        for page in output_pages(api,m['kernel_ref']):
            for item in page.files:
                if item.file_name in expected:
                    with requests.get(item.url,timeout=40,stream=True) as response:
                        response.raise_for_status();raw=bytearray()
                        for block in response.iter_content(65536):
                            raw.extend(block);assert len(raw)<5000000,'Metadata exceeds local limit'
                    assert hashlib.sha256(raw).hexdigest()==expected[item.file_name];checked.append(item.file_name)
                elif item.file_name.endswith(('.wav','.flac')):audio_files+=1
                elif item.file_name.endswith('.npz'):tensor_files+=1
        assert set(checked)==set(expected)
        row=dict(recipient=recipient,metadata=meta,n_metadata_hashes_verified=len(checked),
            audio_filenames_visible=audio_files,tensor_filenames_visible=tensor_files,audio_or_tensor_downloaded=False,
            readback_scope='result_manifest_hash_and_artifact_inventory' if args.result_only else 'all_collected_json_hashes_and_artifact_inventory',
            numerical_consumer_verification=False,content_status=body['status'])
        receipts.append(row);print(json.dumps(row),flush=True)
    suffix='_private_result_readback.json' if args.result_only else '_private_readback.json'
    target=Path('outputs/lanes/c3/provenance')/(args.job+suffix)
    target.write_text(json.dumps(dict(observed_utc=datetime.now(timezone.utc).isoformat(),grants=grants,readbacks=receipts),indent=2)+'\n')


if __name__=='__main__':main()
