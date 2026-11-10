"""Commit an explicit reviewed file list under the shared publication lock."""
import argparse
import fcntl
from pathlib import Path
import re
import subprocess


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--message', required=True)
    parser.add_argument('--push', action='store_true')
    parser.add_argument('paths', nargs='+')
    args = parser.parse_args()
    lock = Path('outputs/v16_20261108T162135Z/local-only/watch/git-publication.lock').open('a')
    fcntl.flock(lock, fcntl.LOCK_EX)
    def git(*args):
        return subprocess.check_output(['git', *args], stderr=subprocess.STDOUT, text=True)
    assert git('branch', '--show-current').strip() == 'research-v5-panel'
    assert not git('diff', '--cached', '--name-only').strip()
    for name in args.paths:
        path = Path(name)
        assert not path.is_absolute() and '..' not in path.parts and path.is_file()
        raw = path.read_bytes()
        assert (b'/' + b'Users' + b'/') not in raw, name
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}', raw), name
    git('add', '--', *args.paths)
    git('diff', '--cached', '--check')
    if git('diff', '--cached', '--name-only').strip():
        print(git('commit', '-m', args.message))
    if args.push:
        print(git('push', 'origin', 'HEAD:refs/heads/research-v5-panel'))
    print(git('rev-parse', 'HEAD').strip())


if __name__ == '__main__':
    main()
