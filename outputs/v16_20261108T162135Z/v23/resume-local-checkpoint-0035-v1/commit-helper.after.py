"""Exact-path publication helper, preserving the lock and all content checks."""
import fcntl
from pathlib import Path
import subprocess
import sys

push = '--push' in sys.argv
args = [a for a in sys.argv[1:] if a != '--push']
message, *paths = args
assert paths
with Path('outputs/v16_20261108T162135Z/local-only/watch/git-publication.lock').open('a') as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip() == 'research-v5-panel'
    assert not subprocess.check_output(['git','diff','--cached','--name-only']).strip()
    for path in paths:
        assert Path(path).exists(), path
    def add_exact_paths():
        import time
        deadline = time.monotonic() + 30
        while True:
            result = subprocess.run(['git', 'add', '--', *paths], text=True,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if result.returncode == 0:
                return
            if 'index.lock' not in result.stderr or 'File exists' not in result.stderr or time.monotonic() >= deadline:
                sys.stderr.write(result.stderr)
                raise subprocess.CalledProcessError(result.returncode, result.args)
            time.sleep(0.5)
    add_exact_paths()
    staged = subprocess.check_output(['git','diff','--cached','--name-only','-z']).split(b'\0')
    staged = [p for p in staged if p]
    with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as reader:
        try:
            for path in staged:
                assert b'\n' not in path and b'\r' not in path
                reader.stdin.write(b':'+path+b'\n')
                reader.stdin.flush()
                header = reader.stdout.readline().split()
                assert len(header) == 3 and header[1] == b'blob', path
                content = reader.stdout.read(int(header[2]))
                assert len(content) == int(header[2]) and reader.stdout.read(1) == b'\n'
                assert (b'/'+b'Users'+b'/') not in content, path.decode()
        finally:
            reader.stdin.close()
        assert reader.wait() == 0
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if staged:
        subprocess.run(['git','commit','-m',message],check=True)
    if push:
        subprocess.run(['git','push','origin','HEAD:refs/heads/research-v5-panel'],check=True)
