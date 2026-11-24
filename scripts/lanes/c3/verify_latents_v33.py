"""Verify latent release metadata and source bindings without local tensors/audio."""
import argparse
import ast
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))


def sha(raw):return hashlib.sha256(raw).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('job');args=parser.parse_args()
    assert args.job.startswith('c3-v33-') and '/' not in args.job
    folder=Path('outputs/lanes/c3/jobs')/args.job
    m=json.loads((folder/'manifest.json').read_text());assert m['private_verified'] and m['status']=='COMPLETE'
    raw=(folder/'run.py').read_bytes();assert sha(raw)==m['script_sha256']
    assert subprocess.check_output(['git','show',m['submission_commit']+':'+str(folder/'run.py')])==raw
    tree=ast.parse(raw);blob=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='BLOB' for t in n.targets))
    payload=json.loads(zlib.decompress(base64.b64decode(blob)));spec=payload['spec']
    for name,source in payload['files'].items():assert sha(source.encode())==spec['source_hashes'][name]
    for o in m['outputs']:
        data=Path(o['path']).read_bytes();assert len(data)==o['bytes'] and sha(data)==o['sha256']
    path=folder/'collected'/m['result_path'];result=json.loads(path.read_text())
    assert result['status'] in {'COMPLETE','PARTIAL_CHECKPOINT'}
    assert result['n_requested']==len(spec['items'])
    assert result['n_complete']==len(result['items'])
    assert len({r['row_id'] for r in result['items']})==len(result['items'])
    requested={r['row_id']:r for r in spec['items']}
    done={r['row_id'] for r in result['items']}
    assert done<=requested.keys()
    assert result['remaining_ids']==[r['row_id'] for r in spec['items'] if r['row_id'] not in done]
    complete=not result['remaining_ids'] and not result['failures']
    assert (result['status']=='COMPLETE')==complete
    assert result['metrics_computed']==0 and result['audio_or_latents_local_to_mac'] is False
    for key in ['contract_sha256','split_lock_sha256','engine']:assert result[key]==spec[key]
    records=[];total=0;parity=[]
    retained = {r['row_id']: r['sha256'] for r in spec.get('resume_receipts', [])}
    if spec.get('parent_source_hashes'):
        from src.lanes.c3.staged_latents_v33 import validate_extension
        validate_extension(spec)
    for summary in result['items']:
        expected=requested[summary['row_id']]
        record_path=path.parent/'items'/summary['row_id']/'record.json';data=record_path.read_bytes()
        assert sha(data)==summary['record_sha256'];r=json.loads(data)
        for key,value in expected.items():assert r[key]==value,key
        if spec.get('parent_source_hashes') and r['row_id'] in retained:
            assert sha(data) == retained[r['row_id']]
            assert r['source_hashes'] == spec['parent_source_hashes']
        else:
            assert r['source_hashes'] == spec['source_hashes']
        for key in ['contract_sha256','split_lock_sha256','dataset_revision','engine']:assert r[key]==spec[key]
        assert r['latent_shape']==[2,64,645] and r['latent_dtype']=='float32'
        assert r['starts']==[0,880640] and r['valid_samples']==[1320960,442360]
        assert r['input_frames']==1323000 and r['score_support']==[0,1320960]
        assert r['sample_rate']==44100 and r['chunk_samples']==1320960 and r['overlap_samples']==440320
        assert r['author_export']=='PCM_16' and r['internal_export']=='FLOAT' and r['seed']==0
        files={f['name']:f for f in r['files']};assert len(files)==len(r['files'])
        assert {'C.flac','X.flac','S.wav','S_FLOAT.wav','Cv_FLOAT.wav','latents.npz'}<=set(files)
        for f in files.values():assert f['bytes']>0 and len(f['sha256'])==64;total+=f['bytes']
        for role in ['C','X']:assert files[role+'.flac']['sha256']==r[role+'_flac_sha256']
        if r['author_cli_parity'] is not None:
            p=r['author_cli_parity'];assert p['max_abs_pcm_delta']<=p['technical_tolerance']==0.0001
            parity.append(dict(row_id=r['row_id'],**p))
        records.append(dict(row_id=r['row_id'],source_id=r['source_id'],sha256=sha(data)))
    assert len(parity)==(1 if records else 0)
    if records:assert parity[0]['row_id']==spec['items'][0]['row_id']
    assert result['runtime']['tf32_matmul'] is True and result['runtime']['tf32_cudnn'] is True
    receipt=dict(status='VERIFIED_METADATA_COMPLETE' if complete else 'VERIFIED_METADATA_PARTIAL',verified_utc=datetime.now(timezone.utc).isoformat(),
        kernel_ref=m['kernel_ref'],version=m['version'],submission_commit=m['submission_commit'],
        n_items=len(records),n_sources=len({r['source_id'] for r in records}),
        n_requested=len(spec['items']),remaining_ids=result['remaining_ids'],failures=result['failures'],
        result_sha256=sha(path.read_bytes()),records=records,remote_artifact_bytes=total,
        author_cli_parity=parity,latent_shape=[2,64,645],dtype='float32',runtime=result['runtime'],
        worker_wall_s=result['wall_s'],allocated_two_gpu_hours=m.get('gpu_hours'),
        local_tensor_or_audio_read=False,consumer_file_and_tensor_checks='PENDING_ON_KAGGLE',
        numerical_resume='PENDING',parent_result=spec.get('parent_result'),
        staged_inputs=spec.get('staged_inputs'),preserved_original_records=len(retained),
        scope='Runtime/data smoke; not scientific metric or training result')
    dest=Path('outputs/lanes/c3/provenance')/(args.job+'_verified.json')
    dest.write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))


if __name__=='__main__':main()
