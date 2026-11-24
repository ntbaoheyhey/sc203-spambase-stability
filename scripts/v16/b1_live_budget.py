"""Refresh concurrent fixed-output accounting without changing study identities.

The validation process never writes fixed_test artifacts. Its cached allocation
can become stale while the existing fixed controller writes those artifacts.
Only that externally owned category is refreshed, and only before a refusal.
All validation reservations, limits, and the 15 GiB headroom remain enforced.
"""
from pathlib import Path
from b1_val_budget import StudyBudget


class LiveStudyBudget(StudyBudget):
    def capacity(self):
        try:
            return super().capacity()
        except RuntimeError as exc:
            if str(exc) != 'Whole-study remaining capacity and headroom no longer fit':
                raise
            total, seen = 0, set()
            for root in self.roots.get('fixed_test', []):
                self.portable(root)
                if not root.exists():
                    continue
                for path in (root, *root.rglob('*')):
                    if path.is_symlink():
                        raise RuntimeError('Symlink found in concurrent fixed output')
                    # A concurrent atomic rename may remove a temporary name.
                    # Refuse this invocation rather than invent an allocation.
                    st = path.stat()
                    if st.st_dev != self.device:
                        raise RuntimeError('Concurrent output changed filesystem')
                    identity = (st.st_dev, st.st_ino)
                    if identity not in seen:
                        total += max(st.st_size, st.st_blocks * 512)
                        seen.add(identity)
            before = self.used.get('fixed_test', 0)
            self.used['fixed_test'] = total
            result = super().capacity()
            self.concurrent_refreshes = getattr(self, 'concurrent_refreshes', [])
            self.concurrent_refreshes.append(dict(previous_bytes=before, actual_bytes=total,
                validation_charge_preserved=self.used['validation'], **result))
            return result

    def report(self):
        return dict(super().report(), concurrent_fixed_refreshes=getattr(self, 'concurrent_refreshes', []))
