"""Conservative cooperative disk envelope, without deleting or rewriting evidence.

This is not an OS quota. Participating writers must declare each write bound and
the controller audits actual allocation at operation boundaries. External disk
consumption is rechecked before each write. Official execution is disconnected.
"""
import fcntl
import os
import shutil
from pathlib import Path

from common import stop

GIB = 2**30
FIXED_LIMIT = 188341739144
VALIDATION_LIMIT = 16*GIB
HEADROOM = 15*GIB


class StudyBudget:
    def __init__(self, lock_path, *, roots, limits, headroom=HEADROOM, scope):
        if scope != 'synthetic':
            raise RuntimeError('Official study budget/gate binding remains disconnected')
        if set(roots) != set(limits) or not roots:
            raise ValueError('One explicit positive limit per allocation category required')
        if type(headroom) is not int or headroom < HEADROOM:
            raise ValueError('At least 15 GiB headroom required')
        if any(type(v) is not int or v <= 0 for v in limits.values()):
            raise ValueError('Positive integer category limits required')
        self.roots = {k: [self.portable(p) for p in values] for k, values in roots.items()}
        flat = [p for values in self.roots.values() for p in values]
        if not flat or len(flat) != len(set(flat)) or any(
                p.is_relative_to(q) or q.is_relative_to(p)
                for i, p in enumerate(flat) for q in flat[i+1:]):
            raise ValueError('Allocation roots must be nonempty and nonoverlapping')
        self.limits = dict(limits)
        self.headroom = headroom
        self.path = self.portable(lock_path)
        self.device = Path.cwd().stat().st_dev
        for p in flat+[self.path.parent]:
            ancestor = p
            while not ancestor.exists():
                ancestor = ancestor.parent
            if ancestor.stat().st_dev != self.device:
                raise ValueError('One physical filesystem required for this envelope')
        self.used = {k: 0 for k in limits}
        self.sizes = {}
        self.write_checks = 0
        self.audit_count = 0
        self.max_charged = dict(self.used)
        self.minimum_free = None
        self.lock = None
        self.audit()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = self.path.open('a')
        try:
            fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.audit()
        except BaseException:
            self.close()
            raise

    @staticmethod
    def portable(name):
        p = Path(name)
        if (p.is_absolute() or not p.parts or '..' in p.parts or p == Path('.') or
                not p.resolve().is_relative_to(Path.cwd().resolve())):
            raise ValueError('A relative workspace path is required')
        for part in [p, *p.parents]:
            if part.is_symlink():
                raise ValueError('Symlinks cannot own budgeted output')
        return p

    def close(self):
        if self.lock is not None and not self.lock.closed:
            fcntl.flock(self.lock, fcntl.LOCK_UN)
            self.lock.close()

    def free(self):
        return shutil.disk_usage(Path.cwd()).free

    def capacity(self):
        stop()
        free = self.free()
        self.minimum_free = free if self.minimum_free is None else min(self.minimum_free, free)
        if any(self.used[k] > self.limits[k] for k in self.limits):
            raise RuntimeError('Category capacity exceeded; preserve all artifacts')
        required = self.headroom + sum(self.limits[k]-self.used[k] for k in self.limits)
        if free < required:
            raise RuntimeError('Whole-study remaining capacity and headroom no longer fit')
        return dict(free_bytes=free, required_free_bytes=required,
                    remaining_bytes={k: self.limits[k]-self.used[k] for k in self.limits})

    def audit(self):
        stop()
        totals = {k: 0 for k in self.limits}
        sizes, seen = {}, set()
        for category, roots in self.roots.items():
            for root in roots:
                self.portable(root)
                if not root.exists():
                    continue
                for path in [root, *root.rglob('*')]:
                    if path.is_symlink():
                        raise RuntimeError('Symlink found in budgeted artifacts')
                    stat = path.stat()
                    if stat.st_dev != self.device:
                        raise RuntimeError('Output moved to a different filesystem')
                    inode = (stat.st_dev, stat.st_ino)
                    size = max(stat.st_size, stat.st_blocks*512)
                    sizes[str(path)] = size
                    if inode not in seen:
                        totals[category] += size
                        seen.add(inode)
        self.used, self.sizes = totals, sizes
        self.audit_count += 1
        return self.capacity()

    def before_write(self, category, path, upper_bytes):
        if self.lock is None or self.lock.closed:
            raise RuntimeError('Closed study budget')
        path = self.portable(path)
        if category not in self.roots or not any(path.is_relative_to(p) for p in self.roots[category]):
            raise ValueError('Write is outside its declared allocation category')
        if type(upper_bytes) is not int or upper_bytes < 0:
            raise ValueError('A nonnegative integer write upper bound is required')
        # Include block rounding, transaction hardlinks and directory metadata.
        # A hardlink is physically deduplicated at the next actual-allocation audit.
        upper = ((upper_bytes+4095)//4096)*4096 + 65536
        previous = self.sizes.get(str(path), 0)
        growth = max(0, upper-previous)
        if self.used[category]+growth > self.limits[category]:
            raise RuntimeError('Write would exceed its category envelope')
        self.capacity()
        self.used[category] += growth
        self.sizes[str(path)] = max(upper, previous)
        self.max_charged[category] = max(self.max_charged[category], self.used[category])
        self.write_checks += 1

    def report(self):
        snapshot = self.audit()
        return dict(scope='synthetic', limits_bytes=self.limits, headroom_bytes=self.headroom,
                    actual_allocated_bytes=self.used, maximum_conservative_charges=self.max_charged,
                    before_write_checks=self.write_checks, actual_allocation_audits=self.audit_count,
                    minimum_observed_free_bytes=self.minimum_free, **snapshot,
                    os_quota=False, output_deleted=False, original_gates_unchanged=True)
