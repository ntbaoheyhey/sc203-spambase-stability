"""Wait for an existing local SC203 mutex, then execute one unchanged tool.

There is no remote retry. This only remedies a local BlockingIOError observed
before the original collector acquired its account lock.
"""
import fcntl
from pathlib import Path
import runpy
import sys
import time

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
import common
import remote

allowed_accounts = {'aajayagh', 'lquangnhtt', 'sirvesta128',
                    'mnhcutephoomaique', 'vientaifjs', 'tietietie',
                    'cementtttt', 'tnpham1710'}
target = Path(sys.argv[1])
assert target.parent in {Path('.qa/v21/scripts'), Path('scripts/v21')}
assert target.is_file() and target != Path(__file__)
original_mutex = remote.mutex


def wait_local(kind='cpu-worker'):
    if kind != 'remote-controller' and not (
        kind.startswith('remote-read-') and kind.removeprefix('remote-read-') in allowed_accounts
    ):
        return original_mutex(kind)
    stream = (common.OUT / ('.' + kind + '.lock')).open('a')
    started = time.monotonic()
    while True:
        common.stop()
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return stream
        except BlockingIOError:
            if time.monotonic() - started >= 45:
                stream.close()
                raise
            time.sleep(0.25)


remote.mutex = wait_local
sys.argv = sys.argv[1:]
try:
    runpy.run_path(str(target), run_name='__main__')
finally:
    remote.mutex = original_mutex
