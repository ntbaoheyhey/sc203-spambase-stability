"""Original retention entry point with the diagnosed metadata-only report repair."""
import json
import b1_val_budget
from budget_report import report
from close_validation import committed
from common import stop


def prepare_retention_parent(directory):
    """Create only the collection root; sample directories stay exclusive."""
    from pathlib import Path
    root = Path(directory)
    if not root.parent.is_dir():
        raise RuntimeError('Expected validation storage parent is absent')
    root.mkdir(exist_ok=True)


if __name__=='__main__':
    stop()
    committed('docs/v16/V18_VALIDATION_COMPLETION_RECOVERY.md')
    committed('scripts/v18/budget_report.py')
    committed('docs/v16/V18_RETENTION_DIAGNOSIS.md')
    from common import OUT
    prepare_retention_parent(OUT/'local-only/b1-official-validation/selected-artifacts')
    b1_val_budget.StudyBudget.report=report
    from retain_selected_validation import run
    print(json.dumps(run(),allow_nan=False))
