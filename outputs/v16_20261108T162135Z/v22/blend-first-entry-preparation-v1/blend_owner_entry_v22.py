"""Bind the certified metadata transport to the unchanged blend scorer."""
import json
from pathlib import Path
import time


def main(spec, session_started):
    from stage_original_metadata_v22 import sha
    from stage_expanded_metadata_v22 import restore_expanded
    from sonic_panel.blend_frontier_execution import main as score
    assert not Path('STOP').exists()
    for name, wanted in spec['entry_source_hashes'].items():
        assert sha(name) == wanted, 'Changed entry or metadata transport'
    proof_pin = spec['metadata_certification']
    assert sha(proof_pin['path']) == proof_pin['sha256']
    proof = json.loads(Path(proof_pin['path']).read_text())
    assert proof['status'] == 'PASS_PINNED_EXPANDED_ORIGINAL_METADATA'
    assert proof['account'] == spec['account'] and proof['version'] == 1
    assert proof['dataset'] == spec['metadata_dataset']
    assert proof['members_sha256'] == spec['members_pin']['sha256']
    candidates = [p for p in Path('/kaggle/input').rglob('members.json')
                  if sha(p) == spec['members_pin']['sha256']]
    assert len(candidates) == 1, 'Missing or ambiguous original metadata dataset'
    listing = candidates[0]
    original = restore_expanded(listing.parent/'blend-original-metadata-v22',
        listing, spec['members_pin'], Path('.'))
    assert original['files'] == proof['first']['files']
    with Path('original-metadata-staging.json').open('x') as stream:
        json.dump(dict(verification=original, certification=proof_pin,
            seconds_since_session_start=time.monotonic()-session_started), stream, indent=2)
    from stage_metric_cache import main as stage_models
    stage_models(spec)
    return score(spec, session_started=session_started)
