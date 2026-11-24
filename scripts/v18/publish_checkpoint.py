"""Publish an explicit portable checkpoint while holding the shared Git lock."""
import argparse
import fcntl
from pathlib import Path
import re
import subprocess


def git(*args):
    return subprocess.check_output(['git', *args], stderr=subprocess.STDOUT)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--message', required=True)
    parser.add_argument('paths', nargs='+')
    args = parser.parse_args()
    lock = Path('outputs/v16_20261108T162135Z/local-only/watch/git-publication.lock')
    with lock.open('a') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        assert git('branch', '--show-current').decode().strip() == 'research-v5-panel'
        assert not git('diff', '--cached', '--name-only').strip(), 'Prepared index must not be mixed'
        for name in args.paths:
            path = Path(name)
            assert not path.is_absolute() and '..' not in path.parts and path.is_file(), name
            raw = path.read_bytes()
            if path.suffix not in ('.png', '.pdf'):
                assert b'/' + b'Users' + b'/' not in raw, 'Nonportable path in ' + name
                assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}', raw), 'Credential pattern in ' + name
        git('add', '-f', '--', *args.paths)
        git('diff', '--cached', '--check')
        assert git('diff', '--cached', '--name-only').strip(), 'Empty checkpoint'
        print(git('commit', '-m', args.message).decode(), end='')
        print(git('push', 'origin', 'HEAD:refs/heads/research-v5-panel').decode(), end='')
        head = git('rev-parse', 'HEAD').decode().strip()
        remote = git('ls-remote', 'origin', 'refs/heads/research-v5-panel').decode().split()[0]
        assert head == remote
        print('Verified remote HEAD:', head)


if __name__ == '__main__':
    main()
