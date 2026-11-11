"""Verify private pinned wheels before the unchanged runtime's offline install."""
from pathlib import Path
import hashlib
import json
import os
import tarfile

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def main(spec):
    expected = json.loads(Path('wheels-expected.json').read_text())
    assert sha('wheels-expected.json') == spec['expected_sha256']
    candidates = list(Path('/kaggle/input').rglob('offline-wheels.bin'))
    assert len(candidates) == 1
    archive = candidates[0]
    assert archive.stat().st_size == spec['archive_size'] and sha(archive) == spec['archive_sha256']
    wheels = Path('/kaggle/working/verified-offline-wheels')
    wheels.mkdir(exist_ok=True)
    pins = {r['filename']:r for r in expected['files']}
    with tarfile.open(archive,'r') as tar:
        assert {m.name for m in tar.getmembers()} == set(pins)
        for item in tar.getmembers():
            pin = pins[item.name]
            assert item.isfile() and item.size == pin['size'] and Path(item.name).name == item.name
            target = wheels/item.name
            if not target.exists():
                with tar.extractfile(item) as source, target.open('xb') as stream:
                    stream.write(source.read())
            assert target.stat().st_size == pin['size'] and sha(target) == pin['sha256']
    # configure() retains its exact version checks and single install/re-exec guard.
    os.environ['PIP_NO_INDEX'] = '1'
    os.environ['PIP_FIND_LINKS'] = str(wheels)
    from kaggle_runtime import configure
    runtime = configure()
    result = dict(status='PASS_OFFLINE_PINNED_BOOTSTRAP', runtime=runtime,
        archive_sha256=spec['archive_sha256'], expected_sha256=spec['expected_sha256'],
        install_transport='PIP_NO_INDEX=1 and verified local wheels; original configure unchanged',
        model_calls=0, metric_calls=0, audio_downloads=0, target_account=spec['account'])
    out = Path('offline-bootstrap'); out.mkdir(exist_ok=False)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(status=result['status'],metric_calls=0,model_calls=0)))
