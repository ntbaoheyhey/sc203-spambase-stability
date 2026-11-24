"""Account for a fixed writer publishing a hardlink during validation scans.

Only the two transaction names used by the unchanged fixed writers may resolve
to their published sibling. Nothing is deleted, ignored, or credited early.
The surviving inode is charged once; missing ordinary files still fail closed.
"""
from pathlib import Path
from common import stop
from b1_conservative_release_budget import ConservativeReleaseBudget


def published_stat(path, category):
    path = Path(path)
    if path.is_symlink():
        raise RuntimeError('Symlink found in budgeted artifacts')
    try:
        return path, path.stat()
    except FileNotFoundError:
        if category != 'fixed_test':
            raise
        if path.name == '.float.npy.gz.pending':
            final = path.with_name('float.npy.gz')
        elif path.name.startswith('.pending-') and path.name.endswith('.json'):
            final = path.with_name(path.name[len('.pending-'):])
        else:
            raise
        if final.is_symlink() or not final.is_file():
            raise RuntimeError('Vanished fixed transaction has no regular published sibling')
        return final, final.stat()


class ConcurrentStudyBudget(ConservativeReleaseBudget):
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
                    resolved, stat = published_stat(path, category)
                    if stat.st_dev != self.device:
                        raise RuntimeError('Output moved to a different filesystem')
                    inode = (stat.st_dev, stat.st_ino)
                    size = max(stat.st_size, stat.st_blocks * 512)
                    sizes[str(resolved)] = size
                    if inode not in seen:
                        totals[category] += size
                        seen.add(inode)
        self.used, self.sizes = totals, sizes
        self.audit_count += 1
        return self.capacity()
