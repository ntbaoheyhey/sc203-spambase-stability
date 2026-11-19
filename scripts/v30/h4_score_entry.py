"""Bootstrap the frozen metric cache before scoring the locked H4 fixed support."""
import hashlib
from pathlib import Path


def main(spec):
    assert Path('/kaggle/input').is_dir()
    for name, digest in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == digest
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    from stage_metric_cache import main as stage
    stage(spec)
    Path('/kaggle/temp').mkdir(parents=True, exist_ok=True)
    assert spec['scoring_profile'] == 'decision'
    assert spec['arms'] == ['C', 'X', 'Z1', 'Z0', 'R1', 'R0']
    from h4_score_worker import main as score
    score(spec)
