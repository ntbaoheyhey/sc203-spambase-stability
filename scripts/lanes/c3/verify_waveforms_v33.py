"""Verify complete or partial waveform transport metadata; never load audio."""
import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib


def sha(data):return hashlib.sha256(data).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('job');args=parser.parse_args()
    assert args.job.startswith('c3-v33-') and '/' not in args.job
    folder=Path('outputs/lanes/c3/jobs')/args.job
    manifest=json.loads((folder/'manifest.json').read_text())
    assert manifest['status'] in {'COMPLETE','ERROR'} and manifest['private_verified']
    raw=(folder/'run.py').read_bytes()
    assert sha(raw)==manifest['script_sha256']
    assert subprocess.check_output(['git','show',manifest['submission_commit']+':'+str(folder/'run.py')])==raw
    tree=ast.parse(raw)
    blob=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign)
              and any(isinstance(t,ast.Name) and t.id=='BLOB' for t in n.targets))
    payload=json.loads(zlib.decompress(base64.b64decode(blob)))
    spec=payload['spec']
    for name,source in payload['files'].items():assert sha(source.encode())==spec['source_hashes'][name]
    for output in manifest['outputs']:
        data=Path(output['path']).read_bytes()
        assert len(data)==output['bytes'] and sha(data)==output['sha256']
    path=folder/'collected'/manifest['result_path'];result=json.loads(path.read_text())
    assert result['model_calls']==result['metric_calls']==0
    assert result['split_lock_sha256']==spec['split_lock_sha256']
    assert result['n_requested']==len(spec['items'])
    assert result['n_complete']==len(result['rows'])
    assert len({r['row_id'] for r in result['rows']})==len(result['rows'])
    from src.lanes.c3.latent.transport import validate_staged_record
    clean_hashes={};total_bytes=0
    for expected,row in zip(spec['items'],result['rows'],strict=False):
        validate_staged_record(row,expected,spec['split_lock_sha256'])
        assert json.loads((path.parent/'items'/row['row_id']/'record.json').read_text())==row
        clean_hashes.setdefault(row['source_id'],set()).add(row['C_pcm_float32_sha256'])
        total_bytes+=sum(file['bytes'] for file in row['files'])
    assert all(len(hashes)==1 for hashes in clean_hashes.values()), 'C differs between source variants'
    complete=result['n_complete']==result['n_requested'] and not result['failures']
    assert (result['status']=='COMPLETE')==complete
    receipt=dict(verified_utc=datetime.now(timezone.utc).isoformat(),kernel_ref=manifest['kernel_ref'],
        version=manifest['version'],submission_commit=manifest['submission_commit'],
        status='VERIFIED_COMPLETE' if complete else 'VERIFIED_PARTIAL',
        n_pairs=result['n_complete'],n_sources=len(clean_hashes),n_requested=result['n_requested'],
        complete_release=complete,source_ids=list(clean_hashes),audio_bytes_remote=total_bytes,
        n_audio_files=2*result['n_complete'],result_sha256=sha(path.read_bytes()),
        dataset_revision=spec['dataset_revision'],split_lock_sha256=spec['split_lock_sha256'],
        failures=result['failures'],local_audio_read=False,
        recipient_audio_hash_verification='Required in Kaggle consumer')
    target=Path('outputs/lanes/c3/provenance')/(args.job+'_verified.json')
    target.write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))


if __name__=='__main__':
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
    main()
