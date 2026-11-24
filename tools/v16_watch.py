#!/usr/bin/env python3
"""v16b metadata watcher: one permitted S2 launch; no scientific decisions."""
import argparse
import contextlib
import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, data, exclusive=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(data, indent=2, allow_nan=False) + '\n'
    if exclusive:
        with path.open('x') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
    else:
        temp = path.with_name(path.name + '.tmp')
        temp.write_text(raw)
        temp.replace(path)


@contextlib.contextmanager
def lock(path, blocking=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB))
        yield


def process_alive(pid, signature):
    result = subprocess.run(['ps', '-p', str(pid), '-o', 'stat=,command='],
                            capture_output=True, text=True)
    line = result.stdout.strip()
    return bool(result.returncode == 0 and line and not line.startswith('Z') and signature in line)


class Watcher:
    def __init__(self, root, config, *, fixture=False):
        self.root = Path(root).resolve()
        self.config = config
        self.fixture = fixture
        self.out = self.root / config['output_root']
        self.watch = self.out / 'watch'
        self.local = self.out / 'local-only/watch'
        self.flags = self.root / 'docs/v16/watch'
        for directory in (self.watch, self.local, self.flags):
            directory.mkdir(parents=True, exist_ok=True)
        self.state_path = self.local / 'state.json'
        self.state = read(self.state_path) if self.state_path.exists() else dict(
            events=[], counters={}, changed_at={}, alive={}, last_publish=time.time())

    def event(self, name, reason):
        if name in self.state['events']:
            return
        stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
        path = self.flags / ('WAKE_CODEX_' + name + '_' + stamp)
        path.touch(exist_ok=False)
        write(path.with_suffix('.json'), dict(utc=utc(), event=name, reason=reason,
              push_wake=False, human_resume=self.config.get('resume_document',
                  'docs/v16/RESUME_v16b.txt')), exclusive=True)
        self.state['events'].append(name)

    def completed_fixed(self):
        for path in sorted((self.out / 'b1-official-fixed/attempts').glob('*/result.json')):
            result = read(path)
            if (result.get('status') == 'SCORES_COMPLETE_ANALYSIS_PENDING'
                    and result.get('completed_samples') == 1400
                    and result.get('expected_samples') == 1400):
                return path, result
        return None

    def prior_s2_intent(self):
        return ((self.watch / 's2-intent.json').exists()
                or any((self.out / 'b1-official-analysis/attempts').glob('*/intent.json'))
                or any(self.out.glob('b1-official-analysis-*-launch.json')))

    def launch_s2(self, completion):
        if (not self.config.get('s2_auto_launch', True)
                or self.prior_s2_intent() or (self.root / 'STOP').exists()):
            return False
        path, receipt = completion
        if not self.fixture:
            for relative in ('tools/v16_watch.py', 'tools/v16_watch_config.json',
                             'scripts/v16/b1_official_analysis.py'):
                committed = subprocess.check_output(['git', 'show', 'HEAD:' + relative], cwd=self.root)
                if committed != (self.root / relative).read_bytes():
                    raise RuntimeError('Uncommitted launch source: ' + relative)
            table = receipt['tables']
            relative = Path(table['path'])
            if relative.is_absolute() or '..' in relative.parts:
                raise RuntimeError('Nonportable completion table path')
            if sha(self.root / relative) != table['sha256']:
                raise RuntimeError('S1 table hash mismatch')
        command = self.config['s2_command']
        write(self.watch / 's2-intent.json', dict(utc=utc(), command=command,
              completion=dict(path=str(path.relative_to(self.root)), sha256=sha(path)),
              once_only=True, new_gpu_hours=0, selection=False), exclusive=True)
        # The exclusive durable intent precedes process creation. An interrupted
        # launch stays ambiguous and must never be retried by this watcher.
        if (self.root / 'STOP').exists():
            write(self.watch / 's2-dispatch.json', dict(utc=utc(), status='STOP_BEFORE_SPAWN'), exclusive=True)
            return False
        env = os.environ.copy()
        env['PYTHONPATH'] = 'scripts/v16:src'
        with (self.local / 's2.log').open('xb') as stream:
            process = subprocess.Popen(command, cwd=self.root, env=env,
                stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT,
                start_new_session=True)
        write(self.watch / 's2-dispatch.json', dict(utc=utc(), status='DISPATCHED', pid=process.pid,
              signature=self.config['s2_signature'], log=str((self.local / 's2.log').relative_to(self.root))), exclusive=True)
        return True

    def snapshot(self):
        fixed = self.out / 'local-only/b1-official-fixed/campaign/samples'
        study = self.out / 'local-only/b1-official-validation/study'
        metrics = self.out / 'local-only/b1-official-validation/execution/metrics'
        processes = dict(self.config['processes'])
        registry = self.config.get('process_registry')
        if registry:
            relative = Path(registry)
            if relative.is_absolute() or '..' in relative.parts:
                raise ValueError('Process registry must be repository-relative')
            path = self.root / relative
            if path.exists():
                entries = read(path)['processes']
                for label, entry in entries.items():
                    if (not isinstance(label, str) or type(entry['pid']) is not int
                            or entry['pid'] <= 0 or not isinstance(entry['signature'], str)
                            or not entry['signature']):
                        raise ValueError('Invalid watched process identity')
                processes.update(entries)
        dispatch = self.watch / 's2-dispatch.json'
        if self.config.get('use_legacy_s2_dispatch', True) and dispatch.exists() and read(dispatch).get('pid'):
            result = read(dispatch)
            processes['s2'] = dict(pid=result['pid'], signature=result['signature'])
        alive = {key: process_alive(value['pid'], value['signature']) for key, value in processes.items()}
        s2_results = sorted((self.out / 'b1-official-analysis/attempts').glob('*/result.json'))
        s3 = self.out / 'validation-final-availability-continuation/result.json'
        kaggle = []
        registry = self.config.get('kaggle_registry')
        if registry and not self.fixture and not (self.root/'STOP').exists():
            relative = Path(registry)
            if relative.is_absolute() or '..' in relative.parts:
                raise ValueError('Portable Kaggle registry required')
            for job in read(self.root/relative)['runs']:
                folder = Path(job['folder'])
                if folder.is_absolute() or '..' in folder.parts:
                    raise ValueError('Portable job folder required')
                latest = self.root/folder/'latest-status.json'
                previous = read(latest) if latest.exists() else {}
                if previous.get('status') not in ('COMPLETE','ERROR','CANCELLED'):
                    env = os.environ.copy()
                    env['KAGGLE_CONFIG_DIR'] = str(Path.home()/'.config/sc203')
                    command = ['.qa/v15-remote/bin/python','scripts/v20/kaggle_job.py','poll',str(folder)]
                    result = subprocess.run(command,cwd=self.root,env=env,capture_output=True,timeout=55)
                    if result.returncode:
                        self.event('KAGGLE_POLL_FAILED_'+folder.name,dict(returncode=result.returncode,manual_diagnosis=True))
                    if latest.exists(): previous = read(latest)
                if previous and (self.root/folder/'submission-intent.json').exists():
                    previous = dict(previous, submitted_utc=read(self.root/folder/'submission-intent.json')['utc'])
                kaggle.append(previous)
                if previous.get('status') in ('COMPLETE','ERROR','CANCELLED'):
                    self.event('KAGGLE_EXIT_'+folder.name,dict(ref=previous['ref'],status=previous['status']))
        return dict(utc=utc(), kaggle=kaggle, fixed_completed=len(list(fixed.glob('*.json'))),
            final_candidate_indexes=sum(bool(re.fullmatch(r'final-[a-f0-9]{64}\.json', p.name))
                                        for p in study.glob('final-*.json')),
            validation_metric_results=len(list(metrics.glob('*/result.json'))),
            s1_complete_receipt=bool(self.completed_fixed()),
            s2_intent_exists=self.prior_s2_intent(),
            s2_result_status=(None if self.config.get('blind_s2_results', False)
                else read(s2_results[-1]).get('status') if s2_results else None),
            s2_results_blinded=self.config.get('blind_s2_results', False),
            s3_result_status=read(s3).get('result', {}).get('status') if s3.exists() else None,
            selection_exists=(self.out / 'b1-official-validation/selection.json').exists(),
            freeze_exists=(self.root / 'FROZEN_SELECTION_v16.json').exists(),
            alive=alive, pids={key: value['pid'] for key, value in processes.items()},
            disk_free_gib=shutil.disk_usage(self.root).free / 2**30,
            stop_exists=(self.root / 'STOP').exists(), watcher_pid=os.getpid(),
            evidence_scope='Metadata only; no scientific values or conclusions', push_wake=False)

    def persist(self, row):
        with (self.watch / 'status.jsonl').open('a') as stream:
            stream.write(json.dumps(row, allow_nan=False) + '\n')
            stream.flush()
            os.fsync(stream.fileno())
        lines = ['# v16b watcher status', 'UTC: ' + row['utc'],
            'Watcher: ' + str(row['watcher_pid']) + ' / ' + row.get('watcher_status', 'RUNNING'),
            f"Fixed S1: {row['fixed_completed']}/1400; completion receipt: {row['s1_complete_receipt']}",
            f"Validation S3: {row['final_candidate_indexes']}/150 indexes; metric results: {row['validation_metric_results']}",
            'Alive: ' + json.dumps(row['alive'], sort_keys=True)
                + '; Kaggle status only: ' + json.dumps(row.get('kaggle', []), sort_keys=True),
            'S2 status: ' + ('BLINDED_V18' if row.get('s2_results_blinded')
                else str(row['s2_result_status'])) + '; intent: ' + str(row['s2_intent_exists']),
            'S3 status: ' + str(row['s3_result_status']) + '; selection: ' + str(row['selection_exists']),
            f"Free disk: {row['disk_free_gib']:.2f} GiB; STOP: {row['stop_exists']}; push wake: OFF",
            'Resume: ' + self.config.get('resume_document', 'docs/v16/RESUME_v16b.txt')
                + '; flags: docs/v16/watch/; metadata is not a verdict.']
        target = self.root / 'docs/v16/WATCH_STATUS.md'
        temp = target.with_suffix('.tmp')
        temp.write_text('\n'.join(lines) + '\n')
        temp.replace(target)
        write(self.state_path, self.state)

    def remote_stalls(self, rows, now=None):
        now = time.time() if now is None else now
        observed = self.state.setdefault('remote_observations', {})
        for row in rows:
            ref, status = row.get('ref'), row.get('status')
            if not ref or status not in ('RUNNING', 'QUEUED'):
                continue
            old = observed.get(ref)
            submitted = dt.datetime.fromisoformat(row['submitted_utc']).timestamp() if row.get('submitted_utc') else now
            since = old['since'] if old and old['status'] == status else now if old else min(submitted, now)
            observed[ref] = dict(status=status, since=since)
            if now-since >= 2700:
                self.event('KAGGLE_STALL_'+ref.split('/')[-1], dict(
                    ref=ref, status=status, unchanged_seconds=now-since,
                    progress_observable=False, manual_diagnosis=True,
                    interpretation='No observable state progress for 45 minutes; this is not proof computation has stalled. No launch or kill action.'))

    def tick(self):
        row = self.snapshot()
        if row['stop_exists'] or (self.watch / 'STOP_WATCHER').exists():
            row['watcher_status'] = 'STOPPED_ROOT_STOP' if row['stop_exists'] else 'STOPPED_CLEANLY'
            self.persist(row)
            return False
        self.remote_stalls(row.get('kaggle', []))
        for label, alive in row['alive'].items():
            if not alive and self.state['alive'].get(label, True):
                self.event('EXIT_' + label, dict(pid=row['pids'][label], process_alive=False))
        counters = dict(fixed=row['fixed_completed'], validation=row['validation_metric_results'])
        # Cached group counts allow S2 progress to be observed without results.
        counters['s2'] = len(list((self.out / 'b1-official-analysis/groups').glob('**/*.json')))
        for label, relative in self.config.get('progress_counters', {}).items():
            path = Path(relative)
            if path.is_absolute() or '..' in path.parts:
                raise ValueError('Portable progress counter required')
            counters[label] = len(list((self.root/path).glob('*.json')))
        now = time.time()
        for name, count in counters.items():
            if self.state['counters'].get(name) != count:
                self.state['changed_at'][name] = now
                if 'STALL_' + name in self.state['events']:
                    self.state['events'].remove('STALL_' + name)
            elif row['alive'].get(name, False) and now - self.state['changed_at'].get(name, now) >= 2700:
                self.event('STALL_' + name, dict(counter=count, unchanged_seconds=now-self.state['changed_at'][name]))
        if row['disk_free_gib'] < 20:
            self.event('LOW_DISK', dict(free_gib=row['disk_free_gib']))
        elif 'LOW_DISK' in self.state['events']:
            self.state['events'].remove('LOW_DISK')
        if row['s2_result_status']:
            self.event('S2_FINISHED', dict(status=row['s2_result_status']))
        if (self.config.get('s2_auto_launch', True) and row['s1_complete_receipt']
                and not row['alive'].get('fixed', False) and not self.prior_s2_intent()):
            try:
                self.launch_s2(self.completed_fixed())
            except Exception as exc:
                self.event('S2_LAUNCH_REFUSED', dict(error_type=type(exc).__name__, manual_diagnosis=True))
            row = self.snapshot()
        self.state.update(counters=counters, alive=row['alive'])
        self.persist(row)
        return True

    def publish(self):
        if self.fixture or time.time() - self.state['last_publish'] < 3600:
            return
        try:
            with lock(self.local / 'git-publication.lock'):
                def git(*args):
                    return subprocess.check_output(['git', *args], cwd=self.root, stderr=subprocess.STDOUT).decode()
                if git('branch', '--show-current').strip() != 'research-v5-panel':
                    raise RuntimeError('Wrong branch')
                if git('diff', '--cached', '--name-only').strip():
                    return  # Never mix a prepared Codex publication with watch files.
                paths = ['docs/v16/WATCH_STATUS.md']
                paths += [str(p.relative_to(self.root)) for p in self.flags.glob('WAKE_CODEX_*') if p.is_file()]
                paths += [str(p.relative_to(self.root)) for p in self.watch.glob('*.json*') if p.is_file()]
                for name in paths:
                    raw = (self.root / name).read_bytes()
                    if (b'/' + b'Users' + b'/') in raw or re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}', raw):
                        raise RuntimeError('Nonportable or secret-looking status')
                git('add', '--', *paths)
                git('diff', '--cached', '--check')
                if git('diff', '--cached', '--name-only').strip():
                    git('commit', '-m', 'docs(v16): watch status ' + utc())
                git('push', 'origin', 'HEAD:refs/heads/research-v5-panel')
                self.state['last_publish'] = time.time()
                write(self.state_path, self.state)
        except BlockingIOError:
            return
        except Exception as exc:
            self.event('WATCH_PUBLICATION_FAILED', dict(error_type=type(exc).__name__, manual_diagnosis=True))
            write(self.state_path, self.state)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--once', action='store_true')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    config = read(root / 'tools/v16_watch_config.json')
    if config.get('push_wake', False):
        raise RuntimeError('Push wake is not enabled; use the verified pull resume path')
    watcher = Watcher(root, config)
    with lock(watcher.local / 'singleton.lock'):
        write(watcher.watch / 'daemon.json', dict(utc=utc(), pid=os.getpid(), interval_seconds=600,
              script_sha256=sha(__file__), push_wake=False))
        while True:
            try:
                keep_running = watcher.tick()
                if keep_running:
                    watcher.publish()
            except Exception as exc:
                watcher.event('WATCHER_ERROR', dict(error_type=type(exc).__name__, manual_diagnosis=True))
                write(watcher.state_path, watcher.state)
                raise
            if not keep_running or args.once:
                break
            deadline = time.monotonic() + 600
            while time.monotonic() < deadline:
                if (root / 'STOP').exists() or (watcher.watch / 'STOP_WATCHER').exists():
                    break
                time.sleep(min(2, max(0, deadline-time.monotonic())))


if __name__ == '__main__':
    main()
