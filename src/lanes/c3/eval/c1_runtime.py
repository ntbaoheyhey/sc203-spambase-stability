"""Kaggle wrapper for byte-pinned C1 metric sources; no local metric execution."""
import base64
import hashlib
import json
from pathlib import Path
import sys
import zlib


def materialize(source_bundle, destination):
    assert (Path('/')/'kaggle/input').is_dir(), 'Metrics run on Kaggle only'
    payload=zlib.decompress(base64.b64decode(source_bundle['payload']))
    assert hashlib.sha256(payload).hexdigest()==source_bundle['payload_sha256']
    files=json.loads(payload)
    assert set(files)==set(source_bundle['files_sha256'])
    destination=Path(destination);destination.mkdir(parents=True,exist_ok=True)
    for name,source in files.items():
        path=Path(name)
        assert not path.is_absolute() and '..' not in path.parts
        assert hashlib.sha256(source.encode()).hexdigest()==source_bundle['files_sha256'][name]
        target=destination/path;target.parent.mkdir(parents=True,exist_ok=True)
        if target.exists():assert target.read_text()==source
        else:target.write_text(source)
    return files


def run(spec, source_bundle):
    materialize(source_bundle,Path.cwd())
    sys.path.insert(0,str(Path.cwd()))
    # The original Extras assumes this parent exists; no metric arithmetic changes.
    (Path('/')/'kaggle/temp').mkdir(parents=True,exist_ok=True)
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    from stage_metric_cache import main as stage
    stage(spec)
    from paired_score_worker import main as score
    score(spec)
