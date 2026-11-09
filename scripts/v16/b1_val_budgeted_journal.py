"""Official-validation adapter; inherited arithmetic retained without modifying live WS3 dependencies.

The original synthetic implementation remains unchanged and separately archived by Git.
"""
import pickle
from b1_val_runner import SelectionRunner
from b1_val_trial_journal import TrialJournal, canonical, digest


class BudgetJournal(TrialJournal):
    def __init__(self, *args, budget, **kwargs):
        self.budget = budget
        super().__init__(*args, **kwargs)

    def _save(self, kind, details):
        raw = pickle.dumps(self.state, protocol=pickle.HIGHEST_PROTOCOL)
        self.budget.before_write('validation', self.directory/('state-'+digest(raw)+'.pickle'), len(raw))
        current = self.path.stat().st_size if self.path.exists() else 0
        bound = current + len(canonical(details)) + len(canonical(self.spec)) + 4096
        self.budget.before_write('validation', self.path, bound)
        return super()._save(kind, details)


class BudgetSelectionRunner(SelectionRunner):
    def __init__(self, *args, budget, **kwargs):
        self.budget = budget
        super().__init__(*args, journal_factory=lambda *a, **kw: BudgetJournal(*a, budget=budget, **kw), **kwargs)

    def _put(self, value):
        raw = canonical(value)+b'\n'
        self.budget.before_write('validation', self.artifacts/(digest(raw)+'.json'), len(raw))
        return super()._put(value)

    def _write_index(self, name, value):
        self.budget.before_write('validation', self.directory/name, 4096)
        return super()._write_index(name, value)
