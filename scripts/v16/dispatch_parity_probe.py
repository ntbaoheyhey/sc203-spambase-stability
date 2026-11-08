"""Launch a local CPU container with a host-side intent and final receipt."""
from common import *
import sys


def main():
    label = sys.argv[1]
    assert label in ['haswell-v2', 'haswell-scalar-v2']
    ctx = launch('dispatch-'+label, __file__, parameters=dict(
        worker='scripts/v16/parity_dispatch_probe.py', label=label,
        image='sc203-v16-parity:x86', new_methods_scored=False, gpu=False))
    folder = OUT/('dispatch-'+label)
    folder.mkdir()
    git_common = subprocess.check_output(['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'], text=True).strip()
    git_worktree = Path(subprocess.check_output(['git', 'rev-parse', '--path-format=absolute', '--git-dir'], text=True).strip())
    relative_git = git_worktree.relative_to(git_common)
    image = subprocess.check_output(['docker', 'inspect', 'sc203-v16-parity:x86', '--format', '{{.Id}}'], text=True).strip()
    put(folder/'intent.json', dict(utc=now(), config=ctx['parameters'],
        image_id=image, worker=artifact('scripts/v16/parity_dispatch_probe.py'),
        read_only_git_metadata=True, input_integrity_checked_by_worker=True))
    args = ['docker', 'run', '--rm', '--platform', 'linux/amd64',
        '-e', 'OPENBLAS_CORETYPE=Haswell', '-e', 'OPENBLAS_NUM_THREADS=1',
        '-e', 'GIT_DIR=/repo-git/'+relative_git.as_posix(), '-e', 'GIT_WORK_TREE=/work',
        '-e', 'GIT_CONFIG_COUNT=1', '-e', 'GIT_CONFIG_KEY_0=safe.directory',
        '-e', 'GIT_CONFIG_VALUE_0=/work', '-v', str(Path.cwd())+':/work',
        '-v', git_common+':/repo-git:ro', '-w', '/work']
    if 'scalar' in label:
        args.extend(['-e', 'NPY_DISABLE_CPU_FEATURES=AVX2,FMA3'])
    args.extend(['sc203-v16-parity:x86', 'python', 'scripts/v16/parity_dispatch_probe.py', label])
    # Raw logs stay local; only redacted bytes are exported.
    raw = OUT/'local-only'/('dispatch-'+label+'.log')
    with raw.open('x') as stream:
        process = subprocess.run(args, stdout=stream, stderr=subprocess.STDOUT)
    log = folder/'run.redacted.log'
    log.write_text(redact(raw.read_text()))
    result = dict(utc=now(), returncode=process.returncode, gpu_hours=0,
        status='COMPLETE' if process.returncode == 0 else 'FAILED', log=artifact(log))
    put(folder/'result.json', result)
    record(ctx, 'v16_dispatch_'+label.replace('-', '_'), [folder/'intent.json',
        folder/'result.json', log], status=result['status'])
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
