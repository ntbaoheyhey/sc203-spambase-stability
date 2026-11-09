"""Original retention entry point with the diagnosed metadata-only report repair."""
import json
import b1_val_budget
from budget_report import report
from close_validation import committed
from common import stop


if __name__=='__main__':
    stop()
    committed('docs/v16/V18_VALIDATION_COMPLETION_RECOVERY.md')
    committed('scripts/v18/budget_report.py')
    b1_val_budget.StudyBudget.report=report
    from retain_selected_validation import run
    print(json.dumps(run(),allow_nan=False))
