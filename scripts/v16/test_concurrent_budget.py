"""Exercise real hardlink publication and storage refusal; no data metrics."""
from common import *
import tempfile
from unittest.mock import patch
from b1_concurrent_budget import published_stat, ConcurrentStudyBudget


def main():
    ctx = launch('concurrent-budget-controls', __file__, parameters=dict(
        synthetic=True, new_metrics=0, new_trials=0, new_gpu_hours=0))
    dest = OUT / 'concurrent-budget-controls'; dest.mkdir()
    put(dest / 'intent.json', dict(utc=now(), implementation=artifact('scripts/v16/b1_concurrent_budget.py')))
    checks = []
    def check(label, condition):
        assert condition, label
        checks.append(label)
    with tempfile.TemporaryDirectory(dir=OUT / 'local-only') as temporary:
        root = Path(temporary); fixed = root / 'fixed'; fixed.mkdir()
        pending = fixed / '.float.npy.gz.pending'; pending.write_bytes(b'exact retained bytes')
        final = fixed / 'float.npy.gz'; os.link(pending, final)
        original = pending.stat(); pending.unlink()
        path, stat = published_stat(pending, 'fixed_test')
        check('published float sibling retains same inode and bytes', path == final and stat.st_ino == original.st_ino)
        p = fixed / '.pending-result.json'; p.write_text('{}')
        f = fixed / 'result.json'; os.link(p, f); p.unlink()
        check('published JSON sibling is charged', published_stat(p, 'fixed_test')[0] == f)
        for path, category in [(pending, 'validation'), (fixed / 'missing.wav', 'fixed_test'),
                               (fixed / '.unknown.pending', 'fixed_test'), (fixed / '.pending-absent.json', 'fixed_test')]:
            try:
                published_stat(path, category)
            except (FileNotFoundError, RuntimeError):
                check('reject missing ' + path.name + ' in ' + category, True)
            else:
                raise AssertionError('Missing nontransaction path accepted')
        symlink = fixed / '.pending-link.json'; sibling = fixed / 'link.json'; sibling.symlink_to('result.json')
        try:
            published_stat(symlink, 'fixed_test')
        except RuntimeError:
            check('reject symlink publication target', True)
        else:
            raise AssertionError('Symlink sibling accepted')
        sibling.unlink()
        # Reproduce the observed race: a directory listing contains the old name
        # and the new final name; both resolve to one physical inode.
        budget = ConcurrentStudyBudget.__new__(ConcurrentStudyBudget)
        budget.roots = {'fixed_test': [fixed]}; budget.limits = {'fixed_test': 2**20}
        budget.device = root.stat().st_dev; budget.audit_count = 0
        budget.capacity = lambda: dict(used=budget.used.copy())
        actual_rglob = Path.rglob
        def listing(path, pattern):
            if path == fixed:
                return iter([pending, final, p, f])
            return actual_rglob(path, pattern)
        with patch.object(Path, 'rglob', listing):
            result = budget.audit()
        expected = sum(max(x.stat().st_size, x.stat().st_blocks * 512) for x in (fixed, final, f))
        check('raced aliases deduplicate to actual inode allocation', result['used']['fixed_test'] == expected)
        check('validation charge keys are not transient aliases', set(budget.sizes) == {str(x) for x in (fixed, final, f)})
    result = dict(utc=now(), status='PASS', passed=len(checks), total=9, checks=checks,
                  new_metrics=0, new_trials=0, new_gpu_hours=0)
    assert result['passed'] == result['total']
    put(dest / 'result.json', result)
    record(ctx, 'v16_concurrent_budget_controls', [dest / 'intent.json', dest / 'result.json'], status='PASS')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
