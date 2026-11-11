"""Upload once and inspect a private non-expanding evidence dataset."""
import json
import os
from pathlib import Path
import shutil
import sys

sys.path[:0] = ['.qa/v21/scripts', 'scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

ROOT = Path('outputs/v16_20261108T162135Z/v22/binary-evidence-transport-v1')


def main():
    assert len(sys.argv) == 2 and sys.argv[1] in ('upload', 'verify')
    import requests
    original_send = requests.adapters.HTTPAdapter.send
    def bounded(adapter, request, **kwargs):
        kwargs['timeout'] = (20, 45)
        return original_send(adapter, request, **kwargs)
    requests.adapters.HTTPAdapter.send = bounded
    manifest = read(ROOT/'manifest.json')
    if sys.argv[1] == 'upload':
        import blend_cache_transport_v22 as transport
        transport.ROOT = ROOT
        transport.OWNER = manifest['owner']
        transport.REF = manifest['dataset']
        transport.main()
        return
    reenter()
    assert (ROOT/'created.json').exists() and not (ROOT/'verified.json').exists()
    progress('PRE-STEP v22/verify binary evidence dataset: authority=v22 5e private SC203 transport; duplicate check=single upload intent/creation and absent verified receipt, original expanded dataset and cancelled kernel retained; account='+manifest['owner']+'/GPU=0. Use owner listing plus version-pinned file listing, avoiding the already-diagnosed GetDataset denial. No audio, model, metric or job call.')
    dest = ROOT/'operations'/('verify-binary-'+utc().replace(':', ''))
    dest.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(__file__, dest/Path(__file__).name)
    os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home()/'.config/sc203')
    from remote_v20c import Session
    from common import redact
    result = dict(utc=utc(), account=manifest['owner'], dataset=manifest['dataset'],
        manifest_sha256=sha(ROOT/'manifest.json'), metric_calls=0, new_jobs=0, gpu_hours=0)
    session = None
    try:
        session = Session(manifest['owner'], dest/'transport', {'ListDatasets', 'ListDatasetFiles'}, read_only_account_lock=True)
        matches = []
        for page in range(1, 101):
            rows = session.api.dataset_list(mine=True, search='sc203-v22-evidence-binary', page=page)
            matches.extend(dict(ref=r.ref.removeprefix('/datasets/'), id=r.id, private=r.is_private,
                version=r.current_version_number) for r in rows if r.ref.removeprefix('/datasets/') == manifest['dataset'])
            if not rows:
                break
        else:
            raise ValueError('Incomplete owner inventory')
        result['matches'] = matches
        assert len(matches) == 1 and matches[0]['private'] and matches[0]['version'] == 1
        listing = session.api.dataset_list_files(manifest['dataset']+'/1', page_size=100)
        observed = {f.name:f.total_bytes for f in listing.dataset_files}
        expected = {p['name']:p['bytes'] for p in manifest['files']}
        result['files'] = observed
        assert not listing.next_page_token and len(observed) == len(listing.dataset_files) and observed == expected
        result.update(status='VERIFIED_PRIVATE_NONEXPANDING_EVIDENCE_INVENTORY', identity=matches[0],
            byte_verification='REQUIRED_AT_MOUNT_BEFORE_USE')
        with (ROOT/'verified.json').open('x') as stream:
            json.dump(result, stream, indent=2); stream.write('\n')
    except BaseException as exc:
        result.update(status='PARKED_BINARY_INVENTORY', error_type=type(exc).__name__, message=redact(str(exc)))
    finally:
        if session:
            session.close()
        requests.adapters.HTTPAdapter.send = original_send
    (dest/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    paths = [ROOT]
    if result['status'].startswith('PARKED'):
        with Path('docs/v21/BLOCKED.md').open('a') as stream:
            stream.write('\n## '+utc()+' — binary evidence inventory parked\n\n- Item: '+result['status']+'.\n- Evidence: `'+str(dest/'result.json')+'`.\n- Attempts: one owner/version inventory; no repeat upload or science.\n- Next alternative: diagnose the saved response and use exact mounted verification if identity/private status is established.\n- User decision: none within private SC203 scope; integrity remains mandatory.\n')
        paths.append('docs/v21/BLOCKED.md')
    progress('RESULT v22/binary evidence inventory: '+result['status']+'; evidence='+str(dest/'result.json'))
    checkpoint('v22 verify private binary evidence inventory', 'Bind one owner-local CPU binary verifier, then whole-source F0 cache materialization and blend scoring after passing verification.', paths)
    print(json.dumps(dict(status=result['status'], files=len(result.get('files', {})))), flush=True)


if __name__ == '__main__':
    main()
