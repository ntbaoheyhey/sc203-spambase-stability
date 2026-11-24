"""Verify the first sparse predecessor from committed original evidence only."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'src']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from blend_sparse_cache_v22 import _owner_from_collection, verified_cache_root


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    return dict(path=str(path), sha256=sha(path))


def main():
    reenter()
    root = Path('outputs/v16_20261108T162135Z')
    dest = root / 'v22/blend-sparse-original-audit-v2'
    assert not dest.exists()
    preparation = pin(root / 'v22/blend-sparse-cache-preparation-v2/receipt.json')
    assert read(preparation['path'])['tests'] == 12
    folder = root / 'v20b/blend-dev-source-01-v22'
    owner = _owner_from_collection(pin(folder / 'metadata-collection.json'))
    progress('PRE-STEP v22/original sparse blend integrity: authority=v22 V change 2 and sections 5b/5e; duplicate check=first owner COMPLETE and original sparse collection already sealed, inspect existing metadata only; account=none/GPU=0. Verify every original imported/new request hash and complete union; no copied audio, metric request, new job or selection.')
    dest.mkdir(parents=True, exist_ok=False)
    _, seals, values = verified_cache_root(owner)
    audit = values['metric_audit']
    record = dict(utc=utc(), status='PASS_ORIGINAL_SPARSE_BLEND_SEALS',
        preparation=preparation, owner=owner, sources=values['result']['sources'],
        samples=values['result']['samples'], sealed_requests=len(seals),
        imported_requests=audit['imported_requests'], new_requests=audit['new_requests'],
        source_hashes=read(preparation['path'])['source_hashes'],
        new_jobs=0, metric_calls=0, gpu_hours=0,
        next='Certify the same sparse transport plus embedded original metadata in the pinned CPU runtime before binding source 02; retain source 01 and endpoints unchanged.')
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    with Path('docs/v22/PARETO_PROTOCOL.md').open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — original sparse predecessor verified\n\n'
            'The first source has ' + str(record['new_requests']) + ' newly owned sealed requests and reuses '
            + str(record['imported_requests']) + ' unchanged original requests. Its incremental collection is '
            'preserved. The strict transport adapter resolves referenced original collections, rejects '
            'duplicate ownership and conflicting bytes, and verifies the complete original audit union. '
            'Twelve synthetic tests pass; the actual original metadata passes without rescoring or audio transfer. '
            'Pinned-runtime certification still precedes the next owner. Evidence: `' + str(dest / 'receipt.json')
            + '`; SHA256 `' + sha(dest / 'receipt.json') + '`.\n')
    progress('RESULT v22/original sparse blend integrity PASS; requests=' + str(len(seals))
        + '; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 verify original sparse blend predecessor seals', record['next'],
        [dest, 'docs/v22/PARETO_PROTOCOL.md'])
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), sealed_requests=len(seals))), flush=True)


if __name__ == '__main__':
    main()
