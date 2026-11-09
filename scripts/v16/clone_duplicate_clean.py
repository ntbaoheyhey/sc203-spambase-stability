"""Share APFS blocks for exact duplicate clean WAVs; preserve all logical files."""
import ctypes
import fcntl
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import traceback

from common import OUT, artifact, launch, now, put, read, record, redact, sha, stop
from b1_official_controller import committed_source


def xattrs(path):
    names = subprocess.check_output(['/usr/bin/xattr', str(path)], text=True).splitlines()
    return {name: subprocess.check_output(['/usr/bin/xattr', '-px', name, str(path)], text=True).replace(' ', '').replace('\n', '') for name in names}


def signature(path):
    s = path.stat()
    return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns


def clone_verified(source, target, expected, before_replace=None):
    """No lossy encoding, hardlinks, symlinks, or copy fallback are permitted."""
    source, target = Path(source), Path(target)
    if source == target or source.is_symlink() or target.is_symlink():
        raise ValueError('Two distinct regular original paths required')
    original = target.stat()
    if not stat.S_ISREG(original.st_mode) or not stat.S_ISREG(source.stat().st_mode):
        raise ValueError('Regular files required')
    signatures = signature(source), signature(target)
    if sha(source) != expected or sha(target) != expected:
        raise RuntimeError('Original clean hashes differ; no replacement')
    temp = target.with_name('.apfs-clone-' + target.name)
    if temp.exists():
        raise RuntimeError('Unresolved clone transaction; inspect before continuation')
    library = ctypes.CDLL(None, use_errno=True)
    clone = library.clonefile
    clone.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int]
    clone.restype = ctypes.c_int
    if clone(os.fsencode(source), os.fsencode(temp), 0):
        raise OSError(ctypes.get_errno(), 'APFS clonefile refused')
    if sha(temp) != expected or temp.stat().st_ino == source.stat().st_ino:
        raise RuntimeError('Independent byte-identical clone required')
    # Restore destination metadata; its original inode alone is superseded.
    original_attrs = xattrs(target)
    for name in xattrs(temp):
        if name not in original_attrs:
            subprocess.run(['/usr/bin/xattr', '-d', name, str(temp)], check=True, capture_output=True)
    for name, value in original_attrs.items():
        if xattrs(temp).get(name) != value:
            subprocess.run(['/usr/bin/xattr', '-wx', name, value, str(temp)], check=True, capture_output=True)
    if xattrs(temp) != original_attrs:
        raise RuntimeError('Destination extended attributes changed')
    os.chmod(temp, stat.S_IMODE(original.st_mode))
    os.utime(temp, ns=(original.st_atime_ns, original.st_mtime_ns))
    with temp.open('rb') as stream:
        os.fsync(stream.fileno())
    if before_replace:
        before_replace()
    if signatures != (signature(source), signature(target)):
        raise RuntimeError('Original file changed during clone; no replacement')
    os.replace(temp, target)
    directory = os.open(target.parent, os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)
    if sha(target) != expected or target.stat().st_size != original.st_size:
        raise RuntimeError('Post-replacement byte verification failed')
    if target.stat().st_mtime_ns != original.st_mtime_ns:
        raise RuntimeError('Original modification timestamp changed')
    return dict(source=artifact(source), target=artifact(target), bytes=original.st_size,
                independent_inode=source.stat().st_ino != target.stat().st_ino,
                original_mtime_preserved=True, logical_artifact_removed=False)


def main():
    stop()
    pin = committed_source('scripts/v16/clone_duplicate_clean.py')
    locks = []
    for root in ('b1-official-fixed', 'b1-official-validation'):
        stream = (OUT/root/'.controller.lock').open('a')
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        locks.append(stream)
    dest = OUT/'apfs-clean-clone'
    dest.mkdir()
    ctx = launch('apfs-clean-clone', __file__, parameters=dict(new_metrics=0,
        new_trials=0, new_gpu_hours=0, logical_files_preserved=True))
    result = None
    try:
        binding_path = OUT/'b1-official-fixed/binding.json'
        rows = read(binding_path)['plan']['rows']
        if len(rows) != 1400:
            raise RuntimeError('Original 1400-sample binding required')
        groups = {}
        for row in rows:
            d = row['audio']['clean']
            p = Path(d['path'])
            if p.is_absolute() or not p.is_relative_to(OUT/'local-only/run1400-wavs-sdkfix'):
                raise ValueError('Only the original local clean WAV inventory is eligible')
            groups.setdefault(d['sha256'], {})[d['path']] = d
        pairs = []
        for expected, paths in sorted(groups.items()):
            names = sorted(paths)
            pairs.extend((names[0], name, expected) for name in names[1:])
        free_before = shutil.disk_usage('.').free
        put(dest/'intent.json', dict(utc=now(), source=pin, binding=artifact(binding_path),
            pairs=pairs, free_before_bytes=free_before,
            action='Verified APFS copy-on-write clones, all logical files and bytes retained'))
        completed = []
        for number, (source, target, expected) in enumerate(pairs):
            stop()
            if artifact(pin['path']) != pin:
                raise RuntimeError('Clone implementation changed')
            entry = dest/'files'/f'{number:04d}'
            entry.mkdir(parents=True)
            put(entry/'intent.json', dict(utc=now(), source=source, target=target, sha256=expected))
            item = clone_verified(source, target, expected, before_replace=stop)
            put(entry/'result.json', dict(utc=now(), status='PASS', **item))
            completed.append(artifact(entry/'result.json'))
            if (number+1) % 100 == 0:
                print(json.dumps(dict(completed=number+1, expected=len(pairs))), flush=True)
        # Verify the complete clean inventory, including retained canonical files.
        for paths in groups.values():
            for path, d in paths.items():
                stop()
                if sha(path) != d['sha256'] or Path(path).stat().st_size != d['bytes']:
                    raise RuntimeError('Full clean-inventory verification failed')
        free_after = shutil.disk_usage('.').free
        result = dict(utc=now(), status='PASS', files_cloned=len(completed),
            clean_files_verified=sum(map(len, groups.values())), distinct_clean_hashes=len(groups),
            logical_artifacts_removed=0, audio_bytes_changed=False, metric_calls=0, new_gpu_hours=0,
            free_before_bytes=free_before, free_after_bytes=free_after,
            observed_free_change_bytes=free_after-free_before,
            free_change_caveat='Concurrent unrelated writes and APFS snapshots affect this observation.',
            completed=completed)
    except BaseException as exc:
        result = dict(utc=now(), status='FAIL', error=redact(str(exc)),
            traceback=redact(traceback.format_exc()), automatic_retry=False, new_gpu_hours=0)
        raise
    finally:
        put(dest/'result.json', result)
        record(ctx, 'v16_apfs_clean_clone', [dest/'intent.json', dest/'result.json'],
               status=result['status'], split='official_test')
        for stream in locks:
            fcntl.flock(stream, fcntl.LOCK_UN)
            stream.close()
    print(json.dumps({k:v for k,v in result.items() if k!='completed'}), flush=True)


if __name__ == '__main__':
    main()
