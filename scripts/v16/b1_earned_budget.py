"""Original category limits, with certified completed-output savings only."""
from b1_val_budget import StudyBudget
from b1_realized_storage import RealizedSavings


class EarnedStudyBudget(StudyBudget):
    def __init__(self,*args,**kwargs):
        self.savings=RealizedSavings();self.last_earned_capacity=None
        super().__init__(*args,**kwargs)

    def capacity(self):
        try:return super().capacity()
        except RuntimeError as exc:
            if str(exc)!='Whole-study remaining capacity and headroom no longer fit':raise
        result=self.savings.capacity(validation_charge=self.used['validation'])
        self.used['fixed_test']=result['used_fixed_bytes']
        self.last_earned_capacity=result
        return result

    def report(self):
        return dict(super().report(),realized_savings=self.last_earned_capacity)
