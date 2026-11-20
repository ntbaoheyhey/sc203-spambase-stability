"""Bind a C3-authored complete prefix to its unchanged original Kaggle artifacts."""
import hashlib
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def validate_projection(selected, mounted):
    """The complete selected release never relabels or modifies the original shard."""
    if (selected['status'] != 'COMPLETE' or selected['failures'] or selected['remaining_ids']
            or selected['n_requested'] != selected['n_complete']
            or selected['n_complete'] != len(selected['items']) or not selected['items']):
        raise ValueError('C3 must author a complete selected-prefix release')
    if (mounted['status'] not in ('COMPLETE', 'PARTIAL_CHECKPOINT') or mounted['failures']
            or mounted['n_complete'] != len(mounted['items'])
            or mounted['n_requested'] < mounted['n_complete']):
        raise ValueError('Original C3 output is not a valid usable checkpoint')
    for key in ('campaign', 'engine', 'contract_sha256', 'split_lock_sha256'):
        if selected[key] != mounted[key]:
            raise ValueError('Selected prefix and original shard differ: '+key)
    if selected['items'] != mounted['items'][:selected['n_complete']]:
        raise ValueError('Selected release must retain the original ordered item bytes and membership')
    if any(item['split'] != 'POOL_TRAIN' for item in selected['items']):
        raise ValueError('Only a canonical POOL_TRAIN prefix may be embedded')


def bind_manifest(data, files, input_root, output_root):
    """Return (manifest_path, data_root); arrays/audio stay in the original mount."""
    expected = data.get('mounted_result_sha256', data['result_sha256'])
    matches = [path for path in Path(input_root).glob('**/c3-v33-latents/result.json')
               if sha(path) == expected]
    if len(matches) != 1:
        raise ValueError('Expected exactly one original hash-bound C3 latent mount')
    mounted = matches[0]
    if 'mounted_result_sha256' not in data:
        return mounted, mounted.parent
    body = files['C3_TRAIN_manifest.json']
    if hashlib.sha256(body.encode()).hexdigest() != data['result_sha256']:
        raise ValueError('Embedded C3 selected-release bytes changed')
    validate_projection(json.loads(body), json.loads(mounted.read_text()))
    target = Path(output_root)/'c3-selected-release.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and target.read_text() != body:
        raise ValueError('Do not overwrite another selected C3 release')
    target.write_text(body)
    return target, mounted.parent
