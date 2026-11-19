"""Reuse the exact decision metric worker; change only H1 routing metadata."""
import json
from pathlib import Path
from package_h1 import sha


def main(spec):
    assert Path('/kaggle/input').is_dir()
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    from stage_metric_cache import main as stage
    stage(spec)
    assert spec['scoring_profile'] == 'decision' and spec['arms'] == ['C', 'X', 'S_off', 'S_on', 'P5']
    from paired_score_worker import main as score
    score(spec)
    path = Path(spec['output_root'])/'result.json'; result = json.loads(path.read_text())
    result.update(status='COMPLETE_H1_SCORE', study='H1', prereg_sha256=spec['prereg_sha256'],
        aliases={'P5K1': 'P5'}, reused_inference=spec['reused_inference'],
        source_bootstrap='Separate full TRAIN64 H1 aggregate; seed 20261119',
        limitations=['Reused TRAIN64 comparator study, not fresh confirmation',
            'Whole/head/tail only; common prefix1320960',
            'Aligned intersection includes C/X/S_off/S_on/P5',
            'P5K1 is an identical-plan alias, not an independent observation'])
    path.write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
