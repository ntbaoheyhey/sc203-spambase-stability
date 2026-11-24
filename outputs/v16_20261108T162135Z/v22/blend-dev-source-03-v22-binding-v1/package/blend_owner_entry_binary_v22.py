"""Stage the certified immutable binary metadata before the original scorer."""
import json
from pathlib import Path
import time


def main(spec, session_started):
    from stage_original_metadata_v22 import restore, sha
    from sonic_panel.blend_frontier_execution import main as score
    assert not Path('STOP').exists()
    for name, wanted in spec['entry_source_hashes'].items():
        assert sha(name) == wanted, 'Changed entry or metadata transport'
    proof_pin = spec['metadata_certification']
    assert sha(proof_pin['path']) == proof_pin['sha256']
    proof = json.loads(Path(proof_pin['path']).read_text())
    assert proof['status'] == 'PASS_PINNED_BINARY_EVIDENCE'
    assert proof['account'] == spec['account'] and proof['version'] == 1
    assert proof['dataset'] == spec['metadata_dataset']
    pins = {p['name']: p for p in proof['files']}
    ap, lp = pins['baseline-original-metadata.bin'], pins['baseline-members.json']
    assert lp['sha256'] == spec['members_pin']['sha256']
    candidates = [p for p in Path('/kaggle/input').rglob(ap['name'])
                  if p.is_file() and p.stat().st_size == ap['bytes'] and sha(p) == ap['sha256']]
    assert len(candidates) == 1, 'Missing or ambiguous certified binary metadata'
    original = restore(candidates[0], ap, candidates[0].parent/lp['name'], lp, Path('.'))
    assert original['files'] == proof['first']['baseline']['files']
    with Path('original-metadata-staging.json').open('x') as stream:
        json.dump(dict(verification=original, certification=proof_pin,
            seconds_since_session_start=time.monotonic()-session_started), stream, indent=2)
    from stage_metric_cache import main as stage_models
    stage_models(spec)
    return score(spec, session_started=session_started)
