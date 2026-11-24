"""Read immutable C2 render controls and C3 DEV_FIT metadata, without audio."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from guards import check_local, ROOT
from account_pool_c4 import metadata
from kaggle_access import authenticate, output_pages

C2_DELIVERY = '64b52d928084b892e15b1712248c77f76a496af5'
C2_CODE = 'dae668e5c6314fb41081e9305cefb302917c974b'
C3_SPLIT = '6a6e3847683fc79997ffba6d55fc38b2d407f97d'
DEST = Path('outputs/lanes/c4/inputs/v33')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(commit, name):
    return subprocess.check_output(['git', 'show', commit+':'+name])


def remote_small(api, ref, relative, expected):
    import requests
    import time
    for attempt in range(3):
        try:
            # Refresh signed URLs after transport failure; never repeat a save.
            found = [entry for page in output_pages(api, ref) for entry in page.files
                     if entry.file_name == relative]
            assert len(found) == 1, 'Expected exactly one bounded metadata output'
            with requests.get(found[0].url, stream=True, timeout=(20, 45)) as response:
                response.raise_for_status()
                value = bytearray()
                for chunk in response.iter_content(65536):
                    value.extend(chunk)
                    assert len(value) < 5_000_000, 'Metadata exceeded the bounded intake'
            value = bytes(value)
            assert sha(value) == expected, 'Metadata hash mismatch'
            return value
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout,
                requests.exceptions.ChunkedEncodingError, requests.exceptions.HTTPError) as error:
            status = getattr(getattr(error, 'response', None), 'status_code', None)
            if isinstance(error, requests.exceptions.HTTPError) and status not in (408, 429, 500, 502, 503, 504):
                raise
            if attempt == 2:
                raise
            print(json.dumps(dict(event='BOUNDED_METADATA_READ_RETRY', kernel_ref=ref,
                path=relative, attempt=attempt + 1, error=type(error).__name__, http_status=status)), flush=True)
            time.sleep((5, 15)[attempt])


def main():
    check_local(ROOT)
    target = DEST/'dft0_renderer_delivery.json'
    assert not target.exists(), 'Preserve the prior renderer intake'
    proof_path = 'outputs/lanes/c2/iad_nct_verified_v33.json'
    proof_raw = read(C2_DELIVERY, proof_path)
    proof = json.loads(proof_raw)
    assert proof['code_commit'] == C2_CODE and proof['tests_passed'] == 12
    folder = 'outputs/lanes/c2/jobs/c2-iad-consumer-r1/'
    manifest = json.loads(read(C2_DELIVERY, folder+'manifest.json'))
    assert manifest['status'] == 'COMPLETE' and manifest['version'] == proof['version'] == 1
    api = authenticate('sirvesta128')
    source = metadata(api, 'kernel', proof['kernel_ref'])
    assert source['private'] and source['version'] == 1
    assert source['source_sha256'] == manifest['script_sha256']
    result_raw = remote_small(api, source['ref'], manifest['result_path'], proof['result_sha256'])
    assert result_raw == read(C2_DELIVERY, proof['result_path'])
    files = {}
    for name, expected in proof['source_hashes'].items():
        raw = read(C2_CODE, name)
        assert sha(raw) == expected == manifest['source_hashes'][name]
        assert name.startswith(('src/lanes/c2/iad/', 'tests/lanes/c2/'))
        relative = name.removeprefix('src/lanes/c2/') if name.startswith('src/') else Path(name).name
        files[relative] = raw.decode()
    training = json.loads((DEST/'dft0_full_e2_delivery.json').read_text())
    for name in ['iad/model.py', 'iad/checkpoint.py', 'iad/losses.py']:
        assert files[name] == training['c2_files'][name], 'Scientific model changed after training'
    baseline = json.loads((DEST/'devfit_p001_delivery.json').read_text())
    stage = baseline['releases']['stage']
    dev_raw = read(stage['commit'], 'outputs/lanes/c3/jobs/c3-v33-stage-fit4-r1/collected/c3-v33-waveforms/result.json')
    assert sha(dev_raw) == stage['result_sha256']
    api = authenticate('hoangan269')
    observed = metadata(api, 'kernel', stage['ref'])
    assert all(observed[k] == stage[k] for k in ['ref', 'private', 'version', 'source_sha256'])
    assert remote_small(api, stage['ref'], 'c3-v33-waveforms/result.json', stage['result_sha256']) == dev_raw
    membership = read(C3_SPLIT, 'outputs/lanes/c3/splits_v33/DEV_FIT_rows.jsonl')
    canonical = {row['row_id']: row for row in map(json.loads, membership.splitlines())}
    dev = json.loads(dev_raw)
    fit = json.loads((DEST/'devfit_p001.json').read_text())
    assert dev['status'] == 'COMPLETE' and not dev['failures'] and len(dev['rows']) == 28
    assert [r['row_id'] for r in dev['rows']] == [r['pair_id'] for r in fit['rows']]
    for row in dev['rows']:
        assert row['split'] == 'DEV_FIT' and row['inner_split'] == 'train'
        assert all(row[k] == v for k, v in canonical[row['row_id']].items())
    delivery = dict(schema='sc203-c4-dft0-renderer-v1', utc=datetime.now(timezone.utc).isoformat(),
        c2_code_commit=C2_CODE, c2_delivery_commit=C2_DELIVERY, c2_proof_sha256=sha(proof_raw),
        c2_proof=proof, c2_consumer_source=source, c2_consumer_result_text=result_raw.decode(),
        files=files, file_hashes={n: sha(body.encode()) for n, body in files.items()},
        dev_source=observed, dev_result_sha256=sha(dev_raw), membership_sha256=sha(membership),
        split_lock_sha256=dev['split_lock_sha256'], source_ids=list(dict.fromkeys(r['source_id'] for r in dev['rows'])),
        row_ids=[r['row_id'] for r in dev['rows']], local_audio_reads=0,
        scope='C2-059 pinned renderer and synthetic/NCT proof; no real DFT0 render or quality claim')
    for name, raw in [('devfit_membership.jsonl', membership), ('devfit_waveforms28_release.json', dev_raw),
                      ('dft0_renderer_delivery.json', (json.dumps(delivery, indent=2)+'\n').encode())]:
        path = DEST/name
        assert not path.exists()
        path.write_bytes(raw)
    print(json.dumps(dict(path=str(target), sha256=sha(target.read_bytes()), sources=len(files), pairs=28)))


if __name__ == '__main__':
    main()
