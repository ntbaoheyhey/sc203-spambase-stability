"""Finish saved v5 importance trials with a JSON-only NumPy scalar adapter.

The original analyzer produces a numpy.bool_ for constant_metric. JSON refuses
that scalar after the 1000 trials have already been saved. Preserve its source
and trial identity; this adapter changes serialization only, not any estimates.
"""

from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path('scripts/v5')))
import analyze_sweep as registered
from sonic_refine.common import now, sha, write_json


def serializable(value):
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, dict):
        return {key: serializable(item) for key, item in value.items()}
    if isinstance(value, list):
        return [serializable(item) for item in value]
    return value


def write_analysis_json(path, value):
    write_json(path, serializable(value))


registered.write_json = write_analysis_json


if __name__ == '__main__':
    root = Path('outputs/v5_panel_20261106T025157Z')
    out = Path('outputs/v7b_20261107T042646Z')
    trials = list((root / 'b2/analysis').glob('*/bootstrap.jsonl'))
    assert len(trials) == 6
    counts = {str(path): len(path.read_text().splitlines()) for path in trials}
    assert set(counts.values()) == {1000}
    hashes = {str(path): sha(path) for path in trials}
    write_json(out / 'importance-serialization-before.json', {
        'utc': now(), 'reason': 'numpy.bool_ constant_metric cannot be serialized by original JSON writer',
        'adapter_sha256': sha(Path(__file__)), 'registered_analyzer_sha256': sha(Path('scripts/v5/analyze_sweep.py')),
        'bootstrap_files': hashes, 'bootstrap_counts': counts,
        'effect_on_statistics': 'None; only numpy scalar to equivalent Python scalar conversion at JSON output'})
    registered.main(root, 3)
    assert hashes == {str(path): sha(path) for path in trials}
    write_json(out / 'importance-serialization-after.json', {
        'utc': now(), 'status': 'completed', 'bootstrap_files_unchanged': True,
        'before_sha256': sha(out / 'importance-serialization-before.json'),
        'summary_sha256': sha(root / 'b2/analysis/summary.json')})
