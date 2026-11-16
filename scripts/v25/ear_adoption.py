"""Review immutable validation summaries against the user's v25k gates."""
import math


def review_ear(validation, code):
    """No score fitting: inspect existing TRAIN statistics and retain raw verdicts."""
    medium=[r for r in validation['rows'] if r['code']==code and r['level']==1]
    reasons=[]
    if validation['phase']!='validation':
        reasons.append('pilot_is_not_full_validation')
    if code not in validation['accepted_codes']:
        reasons.append('worker_TRAIN_gate_not_passed')
    if not validation['calibration'][code]['complete']:
        reasons.append('incomplete_TRAIN_harmless_calibration')
    if len(medium)!=2 or {r['substrate'] for r in medium}!={'C','Cv'}:
        reasons.append('both_C_and_Cv_required')
    for row in medium:
        prefix=row['substrate']+':'
        if row['n_pairs']<40 or row['n_self_valid']<40:
            reasons.append(prefix+'fewer_than_40_valid_sources')
        for name,threshold,direction in [
            ('auc',.85,'minimum'),('order_swap_consistency',.90,'minimum'),
            ('identical_false_alarm_rate',.10,'maximum'),
            ('harmless_false_alarm_rate',.10,'maximum')]:
            value=row.get(name)
            if not isinstance(value,(int,float)) or not math.isfinite(value):
                reasons.append(prefix+name+'_missing')
            elif (value<threshold if direction=='minimum' else value>threshold):
                reasons.append(prefix+name+'_outside_locked_gate')
    return dict(accepted=not reasons,reasons=reasons,
        raw_worker_accepted=code in validation['accepted_codes'],
        authority='REQUEST_v25k_RESUME.md section 3.1; unchanged reported scores and thresholds')
