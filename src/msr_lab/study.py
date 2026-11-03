"""One entry point for the prospective study; no resume, reset or pilot fallback."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys

from .provenance import run_directory, write_json
from .study_locks import (Blocked, design, fingerprint, git, local, require, runtime_snapshot,
                          validate_base)
from .study_selection import development_rows, select_and_power, summarize_test, validate_selection
from .study_outputs import observation_tables, power_table, analysis_tables

LOCK_KEYS_FOR_RECEIPT = ('cohort_lock', 'gate_lock', 'metric_tool_lock', 'device_lock')


def file_ref(path):
    from .common import digest
    return {'path': str(path), 'sha256': digest(path)}


def readiness(root, config):
    """Fast metadata-only checks; full deterministic replay is at confirmation."""
    rows = []
    for key in ('cohort_lock', 'gate_lock', 'metric_tool_lock', 'device_lock', 'N_power'):
        rows.append({'id': key, 'status': 'BLOCKED' if config.get(key) is None else 'PENDING',
                     'reason': 'Required lock is null' if config.get(key) is None else 'Requires full provenance replay'})
    if all(row['status'] == 'PENDING' for row in rows):
        try:
            validate_base(root, config, runtime_snapshot())
        except (Blocked, OSError, KeyError, TypeError, ValueError) as exc:
            rows.append({'id': 'provenance', 'status': 'BLOCKED', 'reason': str(exc)})
    return {'confirmation_open': False, 'test_consumed_by_this_command': False, 'checks': rows,
            'scope': 'metadata only; confirmation requires full gate/power replay and exclusive claim',
            'executor': 'msr_lab.study; never the legacy pilot runner'}


def claim_test(root, config, out):
    """Fixed namespace, exclusive directory, durable receipt before any test I/O.

    Shared results/v3 storage is mandatory across machines/checkouts. A crashed
    or empty directory also consumes the attempt. Never delete it or retry.
    """
    identity = {'design': design(config), 'N_power': config['N_power'],
                'locks': {k: config[k]['sha256'] for k in LOCK_KEYS_FOR_RECEIPT}}
    key = config['cohort_lock']['sha256'] + '-' + fingerprint(identity)
    directory = local(root, 'results/v3/receipt-' + key)
    directory.mkdir(parents=True, exist_ok=False)
    receipt = {'kind': 'v3_exclusive_test_receipt', 'status': 'consumed_before_test_access',
               'commit': git(root, 'rev-parse', 'HEAD'), 'seed': config['seeds'],
               'command': ' '.join(sys.argv), 'config_sha256': fingerprint(config),
               'receipt_config_sha256': fingerprint(identity),
               'cohort_sha256': config['cohort_lock']['sha256'], 'out': str(out),
               'claimed_utc': datetime.now(timezone.utc).isoformat(),
               'policy': 'Permanent, including failure; no automatic resume/retry'}
    with (directory / 'run.json').open('x') as stream:
        stream.write(json.dumps(receipt, indent=2) + '\n')
        stream.flush()
        os.fsync(stream.fileno())
    for path in (directory, directory.parent):
        fd = os.open(path, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    return directory.relative_to(root)


def configure_device():
    # Must run before CUDA initialization. Fail closed on unsupported kernels.
    os.environ['CUBLAS_WORKSPACE_CONFIG'] = ':4096:8'
    import torch
    torch.set_num_threads(4)
    torch.use_deterministic_algorithms(True)
    torch.backends.cudnn.benchmark = False
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False


def execute(root, stage, out, development=None):
    config = json.loads((root / 'configs/research_v3.json').read_text())
    local(root, str(out))
    require(Path(out).parent == Path('results/v3'), 'Fresh direct results/v3/<run_id> required')
    packages = ['torch', 'numpy', 'scipy', 'scikit-learn', 'nara-wpe', 'soundfile']
    kind = 'v3_development' if stage == 'develop' else 'v3_' + stage
    with run_directory(out, ' '.join(sys.argv), seed=config['seeds'], kind=kind, packages=packages) as run:
        run.update(test_consumed=False, design_sha256=fingerprint(design(config)))
        missing = [k for k in ('cohort_lock', 'metric_tool_lock', 'device_lock') if config.get(k) is None]
        if stage == 'confirm':
            missing += [k for k in ('gate_lock', 'N_power') if config.get(k) is None]
        if missing:
            write_json(Path(out) / 'readiness.json', readiness(root, config))
            raise Blocked('Missing locks: ' + ', '.join(missing) + '; confirmation CLOSED; no test access')
        configure_device()
        runtime = runtime_snapshot()
        context = validate_base(root, config, runtime)
        run.update(working_tree_dirty=False, hardware=runtime,
                   locks={k: config[k] for k in ('cohort_lock', 'metric_tool_lock', 'device_lock')},
                   config_sha256=fingerprint(config))
        if stage == 'lock':
            require(development is not None, 'Committed --development bundle JSON required')
            ref = file_ref(Path(development))
            rows = development_rows(root, ref, context['manifest'], config)
            selected = select_and_power(rows, context['manifest'], config)
            write_json(Path(out) / 'gate-lock.json', {'development': ref, 'selection': selected,
                                                     'design_sha256': fingerprint(design(config))})
            power_table(Path(out), selected)
            run['N_power'] = selected['N_power']
            return
        selected = None
        if stage == 'confirm':
            selected = validate_selection(root, config, context)
            run['receipt'] = str(claim_test(root, config, out))
            run['test_consumed'] = True
            # Persist run linkage too; the separate receipt already survives failure.
            write_json(Path(out) / 'run.json', run)
        from .study_audio import Backend, observations
        rows = []
        with (Path(out) / 'observations.jsonl').open('x') as stream:
            for row in observations(root, context['manifest'], config, Backend(), test=stage == 'confirm',
                                    gates=selected['gates'] if selected else None):
                stream.write(json.dumps(row, allow_nan=False) + '\n')
                stream.flush()
                rows.append(row)
        observation_tables(Path(out), rows)
        if stage == 'confirm':
            result = summarize_test(rows, context['manifest'], config)
            write_json(Path(out) / 'analysis.json', result)
            analysis_tables(Path(out), result)
            run['analysis_status'] = result['status']
            run['secondary_not_run'] = context['tools']['not_run']
            require(result['status'] == 'analyzed', 'Test consumed, but complete-song sample size fails; no confirmation claim')
    if stage == 'develop':
        # run.json is final only after the context closes.
        write_json(Path(out) / 'development.json', {'run': file_ref(Path(out) / 'run.json'),
                                                   'observations': file_ref(Path(out) / 'observations.jsonl')})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['preflight', 'runtime', 'develop', 'lock', 'confirm'])
    parser.add_argument('--out', required=True, help='Fresh results/v3/<run_id>')
    parser.add_argument('--development', help='Committed development.json for lock stage only')
    args = parser.parse_args(argv)
    root = Path.cwd()
    try:
        if args.stage in ('preflight', 'runtime'):
            require(Path(args.out).parent == Path('results/v3'), 'Fresh results/v3/<run_id> required')
            with run_directory(args.out, ' '.join(sys.argv), kind='v3_metadata_only') as run:
                data = (readiness(root, json.loads((root / 'configs/research_v3.json').read_text()))
                        if args.stage == 'preflight' else runtime_snapshot())
                write_json(Path(args.out) / (args.stage + '.json'), data)
                run['test_consumed'] = False
            print(json.dumps(data, indent=2))
            return 2 if args.stage == 'preflight' else 0
        execute(root, args.stage, args.out, args.development)
    except (Blocked, OSError, KeyError, TypeError, ValueError) as exc:
        print(f'BLOCKED: {type(exc).__name__}: {exc}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
