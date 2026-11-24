"""Bound original Pareto input discovery; all numerical implementations stay pinned."""
import hashlib
import json
from pathlib import Path
import shutil
import time


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def main(spec):
    started = time.monotonic()
    stage = 'exact-transport-preflight'
    try:
        assert not Path('STOP').exists()
        route = spec['exact_transport']
        assert digest(__file__) == route['entry_sha256']
        cert = route['certificate']
        assert digest(cert['path']) == cert['sha256']
        proof = json.loads(Path(cert['path']).read_text())
        assert proof['status'] == 'PASS_EXACT_PARETO_LAUNCH'
        assert proof['tests'] == 34 and proof['failures'] == proof['errors'] == 0
        assert digest('pareto_exact_mount.py') == proof['source_hashes']['pareto_exact_mount.py']
        from pareto_exact_mount import exact_report
        report_dir = 'blend-parallel-render' if spec['scorer_kind'] == 'blend' else spec['arm'].lower() + '-f0-rendered'
        exact_report('/kaggle/input', spec['exact_mount']['owner_ref'], report_dir,
                     spec['render_result']['sha256'])
        stage = 'offline-bootstrap'
        wheel = Path('/kaggle/input/datasets') / route['wheel_dataset'] / 'offline-wheels.bin'
        assert wheel.is_file() and not wheel.is_symlink()
        assert wheel.stat().st_size == spec['offline_bootstrap']['archive_size']
        assert digest(wheel) == spec['offline_bootstrap']['archive_sha256']
        import offline_bootstrap_worker as bootstrap
        original_path = bootstrap.Path
        class WheelRoot:
            def rglob(self, pattern):
                assert pattern == 'offline-wheels.bin'
                return iter([wheel])
        bootstrap.Path = lambda value: WheelRoot() if value == '/kaggle/input' else original_path(value)
        try:
            bootstrap.main(spec['offline_bootstrap'])
        finally:
            bootstrap.Path = original_path
        stage = 'original-joint-metadata'
        compact = route['compact_certificate']
        assert digest(compact['path']) == compact['sha256']
        compact_proof = json.loads(Path(compact['path']).read_text())
        assert compact_proof['status'] == 'VERIFIED_BYTE_IDENTICAL_COMPACT_PLAN'
        for field in spec['mounted_joint_fields']:
            binding = spec[field]
            leaf = Path(binding['path']).name
            mounted = Path('/kaggle/input/notebooks') / route['compact_ref'] / 'joint-request-plan' / leaf
            assert mounted.is_file() and not mounted.is_symlink() and digest(mounted) == binding['sha256']
            target = Path(binding['path'])
            assert not target.exists()
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(mounted, target)
            assert digest(target) == binding['sha256']
        stage = 'exact-original-metric-assets'
        # The original manifest and model stager retain every size/hash check.
        # Only its input search root is narrowed to the certified cache export.
        import stage_metric_cache as cache
        original_cache_main = cache.main
        cache_root = Path('/kaggle/input/notebooks') / route['metric_cache_ref'] / 'sc203-private-cache'
        assert cache_root.is_dir() and not cache_root.is_symlink()
        def scoped_cache_main(value):
            manifest = Path('metric-cache-manifest.json')
            assert cache.digest(manifest) == value['metric_cache_manifest_sha256']
            result = cache.stage(value, json.loads(manifest.read_text()), inputs=cache_root)
            with Path('metric-cache-mount-verification.json').open('x') as stream:
                json.dump(result, stream, indent=2)
                stream.write('\n')
        cache.main = scoped_cache_main
        extras = None
        if spec['scorer_kind'] == 'blend':
            import ablation_metrics as extras
            original_extras_path = extras.Path
            build = Path('/kaggle/input/notebooks') / route['visqol_ref'] / 'visqol-build/result.json'
            assert build.is_file() and not build.is_symlink()
            class VisqolRoot:
                def rglob(self, pattern):
                    assert pattern == 'visqol-build/result.json'
                    return iter([build])
            extras.Path = lambda value: VisqolRoot() if value == '/kaggle/input' else original_extras_path(value)
        stage = 'certified-scoring'
        print(json.dumps(dict(phase='EXACT_TRANSPORT_READY', owner=spec['render_owner'],
                              setup_seconds=time.monotonic() - started)), flush=True)
        try:
            if spec['scorer_kind'] == 'blend':
                from sonic_panel.blend_parallel_score import main as score
            else:
                from sonic_panel.f0_pq_execution import main as score
            score(spec, started)
        finally:
            cache.main = original_cache_main
            if extras is not None:
                extras.Path = original_extras_path
    except BaseException as exc:
        failure = Path('pareto-launch-failure.json')
        if not failure.exists():
            failure.write_text(json.dumps(dict(status='PRESERVED_PARETO_LAUNCH_FAILURE',
                stage=stage, error_type=type(exc).__name__, guard=str(exc)[:1000])) + '\n')
        raise
